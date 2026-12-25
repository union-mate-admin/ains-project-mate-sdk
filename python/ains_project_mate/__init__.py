"""Project Mate: the Python client (Python 3.11+).

Thin ergonomic wrapper over the Project Mate REST API with workspace/actor/session
headers, automatic Idempotency-Key retries, conditional ETag polling (304 Not Modified),
and typed errors. Generated OpenAPI data classes are bundled under ``ains_tracker_api``.
"""

from __future__ import annotations

import datetime
import email.utils
import math
import random
import re
import time
import urllib.parse
import uuid
from collections.abc import Callable, Iterator
from typing import Any, Literal

import httpx2

from .webhooks import WebhookSignatureError, verify_webhook

__all__ = [
    "ProjectMate",
    "ProjectMateError",
    "InvalidRequestError",
    "AuthenticationError",
    "BalanceEmptyError",
    "ForbiddenError",
    "NotFoundError",
    "ConflictError",
    "VersionConflictError",
    "AssignedConflictError",
    "IdempotencyConflictError",
    "IdempotencyInProgressError",
    "PreconditionFailedError",
    "TooLargeError",
    "RateLimitError",
    "UnavailableError",
    "ConnectionError",
    "InvalidResponseError",
    "WebhookSignatureError",
    "verify_webhook",
    "DEFAULT_BASE_URL",
]
__version__ = "0.3.4"

ActorKind = Literal["agent", "person"]
# why a waiting item waits: for a person, or for a problem to be fixed
WaitingOn = Literal["person", "problem"]
DEFAULT_BASE_URL = "https://projects.ai-no-te.io"
_SAFE_SEG = re.compile(r"\A[A-Za-z0-9._:@+-]+\Z")
_BAD_SEG = re.compile(r"[/\\%\s\x00-\x1f\x7f]")
_UNSET: Any = object()


class ProjectMateError(Exception):
    """Base error for Project Mate API failures."""

    def __init__(
        self,
        message: str,
        status: int,
        code: str,
        detail: str | None = None,
        data: dict[str, Any] | None = None,
        request_id: str | None = None,
    ):
        super().__init__(message)
        self.status = status
        self.code = code
        self.detail = detail
        self.data = data
        self.request_id = request_id
        self.retry_after: float | None = None
        self.idempotency_key: str | None = None

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(status={self.status}, code={self.code!r}, "
            f"detail={self.detail!r}, request_id={self.request_id!r}, message={str(self)!r})"
        )


class InvalidRequestError(ProjectMateError):
    pass


class AuthenticationError(ProjectMateError):
    pass


class BalanceEmptyError(ProjectMateError):
    pass


class ForbiddenError(ProjectMateError):
    pass


class NotFoundError(ProjectMateError):
    pass


class ConflictError(ProjectMateError):
    pass


class VersionConflictError(ConflictError):
    """409 version_conflict: stale expected_version. Inspect ``current_version`` before retrying."""

    def __init__(
        self,
        message: str,
        status: int,
        code: str,
        detail: str | None = None,
        data: dict[str, Any] | None = None,
        request_id: str | None = None,
    ):
        super().__init__(message, status, code, detail, data, request_id)
        cv = data.get("current_version") if isinstance(data, dict) else None
        self.current_version: int | None = cv if isinstance(cv, int) and not isinstance(cv, bool) else None


class AssignedConflictError(ConflictError):
    """409 conflict (detail: assigned): another actor holds the item."""

    def __init__(
        self,
        message: str,
        status: int,
        code: str,
        detail: str | None = None,
        data: dict[str, Any] | None = None,
        request_id: str | None = None,
    ):
        super().__init__(message, status, code, detail, data, request_id)
        d = data if isinstance(data, dict) else {}
        self.holder: str | None = d.get("holder")
        self.session: str | None = d.get("session")
        self.lease_until: str | None = d.get("lease_until")
        self.state: str | None = d.get("state")


class IdempotencyConflictError(ConflictError):
    pass


class IdempotencyInProgressError(IdempotencyConflictError):
    """409 conflict (detail: in_progress): retried with backoff and the same Idempotency-Key."""


class PreconditionFailedError(ProjectMateError):
    pass


class TooLargeError(ProjectMateError):
    pass


class RateLimitError(ProjectMateError):
    pass


class UnavailableError(ProjectMateError):
    pass


class ConnectionError(ProjectMateError):  # noqa: A001
    pass


class InvalidResponseError(ProjectMateError):
    pass


_BY_STATUS: dict[int, type[ProjectMateError]] = {
    400: InvalidRequestError,
    401: AuthenticationError,
    402: BalanceEmptyError,
    403: ForbiddenError,
    404: NotFoundError,
    409: ConflictError,
    412: PreconditionFailedError,
    413: TooLargeError,
    415: InvalidRequestError,
    422: InvalidRequestError,
    429: RateLimitError,
}


def _classify(status: int, code: str, detail: str | None, message: str = "") -> type[ProjectMateError]:
    if code == "version_conflict":
        return VersionConflictError
    if status == 409 and detail == "assigned":
        return AssignedConflictError
    if status == 409 and detail == "in_progress":
        return IdempotencyInProgressError
    if status == 409 and (
        detail == "idempotency_result_unavailable"
        or (detail == "key_taken" and "idempotency" in message.lower())
    ):
        return IdempotencyConflictError
    if status in _BY_STATUS:
        return _BY_STATUS[status]
    return UnavailableError if status >= 500 else ProjectMateError


def _retryable(err: ProjectMateError) -> bool:
    return (
        err.status == 0
        or err.status == 429
        or err.status >= 500
        or isinstance(err, IdempotencyInProgressError)
        or (err.status == 409 and err.detail == "busy")
    )


def _seg(val: str) -> str:
    if not isinstance(val, str) or not val or val in (".", "..") or _BAD_SEG.search(val):
        raise ValueError("path identifier must be a single non-empty segment without '/', '\\\\', '%', whitespace, or dot segments.")
    return val if _SAFE_SEG.fullmatch(val) else urllib.parse.quote(val, safe="")


def _retry_after(header: str | None, data_retry: Any = None) -> float | None:
    raw = (header or "").strip() or (str(data_retry).strip() if data_retry is not None else "")
    if not raw:
        return None
    try:
        secs = float(raw)
        if math.isfinite(secs):
            return max(0.0, secs)
        return None
    except ValueError:
        pass
    try:
        iso_dt = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if iso_dt.tzinfo is None:
            iso_dt = iso_dt.replace(tzinfo=datetime.timezone.utc)
        return max(0.0, iso_dt.timestamp() - time.time())
    except ValueError:
        pass
    try:
        dt = email.utils.parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        return max(0.0, dt.timestamp() - time.time())
    except (TypeError, ValueError):
        return None


def _clean(d: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in d.items() if v is not _UNSET and v is not None}


class ProjectMate:
    """Client for the Project Mate API."""

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        *,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
        max_retries: int = 2,
        timeout: float = 30.0,
        max_retry_delay: float = 60.0,
        sleep: Callable[[float], Any] = time.sleep,
        client: httpx2.Client | None = None,
    ):
        if not api_key:
            raise ValueError("api_key is required: create one in the console.")
        if isinstance(max_retries, bool) or not isinstance(max_retries, int) or max_retries < 0:
            raise ValueError("max_retries must be an integer >= 0.")
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be > 0.")
        if not math.isfinite(max_retry_delay) or max_retry_delay < 0:
            raise ValueError("max_retry_delay must be >= 0.")
        self._key = api_key
        self._base = base_url.rstrip("/")
        self._workspace = workspace
        self._actor = actor
        self._actor_kind = actor_kind
        self._session = session
        self._retries = max_retries
        self._timeout = timeout
        self._max_delay = max_retry_delay
        self._sleep = sleep
        self._owns_client = client is None
        self._client = client or httpx2.Client(
            base_url=self._base,
            timeout=httpx2.Timeout(timeout),
            headers={"accept": "application/json", "user-agent": f"ains-project-mate-python/{__version__}"},
        )

    def __repr__(self) -> str:
        return f"ProjectMate(base_url={self._base!r}, workspace={self._workspace!r})"

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> ProjectMate:
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    def with_context(
        self,
        *,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> ProjectMate:
        """Returns a lightweight scoped client sharing the same connection pool and credentials."""
        return ProjectMate(
            api_key=self._key,
            base_url=self._base,
            workspace=workspace if workspace is not None else self._workspace,
            actor=actor if actor is not None else self._actor,
            actor_kind=actor_kind if actor_kind is not None else self._actor_kind,
            session=session if session is not None else self._session,
            max_retries=self._retries,
            timeout=self._timeout,
            max_retry_delay=self._max_delay,
            sleep=self._sleep,
            client=self._client,
        )

    # ---- Projects ------------------------------------------------------------------------------------------------

    def list_projects(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            "/tracker/v1/projects",
            params=_clean({"limit": limit, "cursor": cursor}),
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def create_project(
        self,
        key: str,
        name: str,
        *,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            "/tracker/v1/projects",
            json_body={"key": key, "name": name},
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    # ---- Items ---------------------------------------------------------------------------------------------------

    def list_items(
        self,
        *,
        project_id: str | None = None,
        status: str | None = None,
        waiting_on: WaitingOn | None = None,
        priority: str | None = None,
        assignee: str | None = None,
        owner: ActorKind | None = None,
        tag: str | None = None,
        q: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        if_none_match: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        """Lists one page of items. Pass ``if_none_match`` from a prior result's ``etag`` for free 304 polling."""
        extra = {"If-None-Match": if_none_match} if if_none_match else None
        st, body, etag = self._request(
            "GET",
            "/tracker/v1/items",
            params=_clean(
                {
                    "project_id": project_id,
                    "status": status,
                    "waiting_on": waiting_on,
                    "priority": priority,
                    "assignee": assignee,
                    "owner": owner,
                    "tag": tag,
                    "q": q,
                    "limit": limit,
                    "cursor": cursor,
                }
            ),
            extra_headers=extra,
            accept_304=True,
            ctx=(workspace, actor, actor_kind, session),
        )
        if st == 304:
            return {"modified": False, "etag": etag}
        out: dict[str, Any] = {"modified": True, "items": body.get("items", []), "etag": etag}
        if "next_cursor" in body:
            out["next_cursor"] = body["next_cursor"]
        return out

    def iter_items(
        self,
        *,
        project_id: str | None = None,
        status: str | None = None,
        waiting_on: WaitingOn | None = None,
        priority: str | None = None,
        assignee: str | None = None,
        owner: ActorKind | None = None,
        tag: str | None = None,
        q: str | None = None,
        limit: int | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> Iterator[dict[str, Any]]:
        cursor: str | None = None
        while True:
            page = self.list_items(
                project_id=project_id,
                status=status,
                waiting_on=waiting_on,
                priority=priority,
                assignee=assignee,
                owner=owner,
                tag=tag,
                q=q,
                limit=limit,
                cursor=cursor,
                workspace=workspace,
                actor=actor,
                actor_kind=actor_kind,
                session=session,
            )
            yield from page["items"]
            cursor = page.get("next_cursor")
            if not cursor:
                return

    def create_item(
        self,
        title: str,
        *,
        project_id: str | None = None,
        description: str | None = None,
        status: str | None = None,
        waiting_on: WaitingOn | None = None,
        priority: str | None = None,
        parent_id: str | None = None,
        linked_ids: list[str] | None = None,
        links: list[dict[str, str]] | None = None,
        tags: list[str] | None = None,
        due_date: str | None = None,
        assignee: str | None = None,
        assignee_kind: ActorKind | None = None,
        request_id: str | None = None,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        body = _clean(
            {
                "title": title,
                "project_id": project_id,
                "description": description,
                "status": status,
                "waiting_on": waiting_on,
                "priority": priority,
                "parent_id": parent_id,
                "linked_ids": linked_ids,
                "links": links,
                "tags": tags,
                "due_date": due_date,
                "assignee": assignee,
                "assignee_kind": assignee_kind,
                "request_id": request_id,
            }
        )
        return self._request(
            "POST",
            "/tracker/v1/items",
            json_body=body,
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def get_item(
        self,
        item_id: str,
        *,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            f"/tracker/v1/items/{_seg(item_id)}",
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def update_item(
        self,
        item_id: str,
        *,
        expected_version: int,
        title: Any = _UNSET,
        description: Any = _UNSET,
        status: Any = _UNSET,
        waiting_on: Any = _UNSET,
        priority: Any = _UNSET,
        parent_id: Any = _UNSET,
        linked_ids: Any = _UNSET,
        links: Any = _UNSET,
        tags: Any = _UNSET,
        due_date: Any = _UNSET,
        assignee: Any = _UNSET,
        assignee_kind: Any = _UNSET,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        # Preserve explicit None values (e.g. assignee=None to release, due_date=None to clear) while omitting unset fields.
        raw = {
            "expected_version": expected_version,
            "title": title,
            "description": description,
            "status": status,
            "waiting_on": waiting_on,
            "priority": priority,
            "parent_id": parent_id,
            "linked_ids": linked_ids,
            "links": links,
            "tags": tags,
            "due_date": due_date,
            "assignee": assignee,
            "assignee_kind": assignee_kind,
        }
        body = {k: v for k, v in raw.items() if v is not _UNSET}
        return self._request(
            "PATCH",
            f"/tracker/v1/items/{_seg(item_id)}",
            json_body=body,
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def remove_item(
        self,
        item_id: str,
        *,
        expected_version: int | None = None,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> None:
        self._request(
            "DELETE",
            f"/tracker/v1/items/{_seg(item_id)}",
            params=_clean({"expected_version": expected_version}),
            write=True,
            empty_ok=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )

    # ---- Assignment & hand-offs ----------------------------------------------------------------------------------

    def assign_next(
        self,
        *,
        filter: dict[str, Any] | None = None,  # noqa: A002
        assignee: str | None = None,
        session: str | None = None,
        lease_seconds: int | None = None,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session_header: str | None = None,
    ) -> dict[str, Any] | None:
        """Takes the next free item, or returns ``None`` when nothing matched (HTTP 204)."""
        body = _clean({"filter": filter, "assignee": assignee, "session": session, "lease_seconds": lease_seconds})
        st, out, _ = self._request(
            "POST",
            "/tracker/v1/items/assign-next",
            json_body=body,
            write=True,
            empty_ok=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session_header),
        )
        return None if st == 204 else out

    def assign_item(
        self,
        item_id: str,
        *,
        assignee: str | None = None,
        session: str | None = None,
        lease_seconds: int | None = None,
        takeover: bool | None = None,
        reason: str | None = None,
        note: str | None = None,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session_header: str | None = None,
    ) -> dict[str, Any]:
        body = _clean(
            {
                "assignee": assignee,
                "session": session,
                "lease_seconds": lease_seconds,
                "takeover": takeover,
                "reason": reason,
                "note": note,
            }
        )
        return self._request(
            "POST",
            f"/tracker/v1/items/{_seg(item_id)}/assign",
            json_body=body,
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session_header),
        )[1]

    def set_handoff_note(
        self,
        item_id: str,
        note: str,
        *,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "PATCH",
            f"/tracker/v1/items/{_seg(item_id)}/assign",
            json_body={"note": note},
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def release_item(
        self,
        item_id: str,
        *,
        takeover: bool | None = None,
        reason: str | None = None,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> None:
        params = _clean({"takeover": "true" if takeover else ("false" if takeover is False else None), "reason": reason})
        self._request(
            "DELETE",
            f"/tracker/v1/items/{_seg(item_id)}/assign",
            params=params,
            write=True,
            empty_ok=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )

    def renew_assignment(
        self,
        item_id: str,
        *,
        lease_seconds: int | None = None,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/tracker/v1/items/{_seg(item_id)}/assign/renew",
            json_body=_clean({"lease_seconds": lease_seconds}),
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    # ---- Comments & history --------------------------------------------------------------------------------------

    def list_comments(
        self,
        item_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        order: Literal["asc", "desc"] | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            f"/tracker/v1/items/{_seg(item_id)}/comments",
            params=_clean({"limit": limit, "cursor": cursor, "order": order}),
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def add_comment(
        self,
        item_id: str,
        text: str,
        *,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/tracker/v1/items/{_seg(item_id)}/comments",
            json_body={"text": text},
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def list_history(
        self,
        item_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        order: Literal["asc", "desc"] | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            f"/tracker/v1/items/{_seg(item_id)}/history",
            params=_clean({"limit": limit, "cursor": cursor, "order": order}),
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    # ---- Sessions & actors ---------------------------------------------------------------------------------------

    def list_sessions(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        state: Literal["active", "ended", "gone"] | None = None,
        actor_filter: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            "/tracker/v1/sessions",
            params=_clean({"limit": limit, "cursor": cursor, "state": state, "actor": actor_filter}),
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def end_session(
        self,
        session_id: str,
        *,
        mode: Literal["release", "keep"] | None = None,
        state: Literal["ended", "gone"] | None = None,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/tracker/v1/sessions/{_seg(session_id)}/end",
            json_body=_clean({"mode": mode, "state": state}),
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def label_session(
        self,
        session_id: str,
        label: str,
        *,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "PATCH",
            f"/tracker/v1/sessions/{_seg(session_id)}",
            json_body={"label": label},
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def release_actor_assignments(
        self,
        actor_id: str,
        *,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "DELETE",
            f"/tracker/v1/actors/{_seg(actor_id)}/assignments",
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    # ---- Workspace & embed ---------------------------------------------------------------------------------------

    def get_settings(
        self,
        *,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            "/tracker/v1/workspace/settings",
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def set_settings(
        self,
        *,
        require_assignment: bool | None = None,
        require_review: bool | None = None,
        takeover: Literal["stale_only", "open"] | None = None,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "PATCH",
            "/tracker/v1/workspace/settings",
            json_body=_clean({"require_assignment": require_assignment, "require_review": require_review, "takeover": takeover}),
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def list_webhooks(
        self,
        *,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            "/tracker/v1/workspace/webhooks",
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def create_webhook(
        self,
        url: str,
        *,
        events: list[str] | None = None,
        description: str | None = None,
        enabled: bool | None = None,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            "/tracker/v1/workspace/webhooks",
            json_body=_clean({"url": url, "events": events, "description": description, "enabled": enabled}),
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def update_webhook(
        self,
        webhook_id: str,
        *,
        url: str | None = None,
        events: list[str] | None = None,
        description: str | None = None,
        enabled: bool | None = None,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "PATCH",
            f"/tracker/v1/workspace/webhooks/{_seg(webhook_id)}",
            json_body=_clean({"url": url, "events": events, "description": description, "enabled": enabled}),
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def delete_webhook(
        self,
        webhook_id: str,
        *,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> None:
        self._request(
            "DELETE",
            f"/tracker/v1/workspace/webhooks/{_seg(webhook_id)}",
            write=True,
            empty_ok=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )

    def export_workspace(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            "/tracker/v1/workspace/export",
            params=_clean({"limit": limit, "cursor": cursor}),
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def delete_workspace(
        self,
        *,
        idempotency_key: str | None = None,
        workspace: str | None = None,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "DELETE",
            "/tracker/v1/workspace",
            write=True,
            idempotency_key=idempotency_key,
            ctx=(workspace, actor, actor_kind, session),
        )[1]

    def mint_embed_token(
        self,
        origin: str,
        *,
        actor: str | None = None,
        actor_kind: ActorKind | None = None,
        read_only: bool | None = None,
        scopes: list[str] | None = None,
        project_ids: list[str] | None = None,
        ttl_seconds: int | None = None,
        workspace: str | None = None,
        actor_header: str | None = None,
        actor_kind_header: ActorKind | None = None,
        session: str | None = None,
    ) -> dict[str, Any]:
        """Mints a short-lived, single-use embed token from your server."""
        body = _clean(
            {
                "origin": origin,
                "actor": actor,
                "actor_kind": actor_kind,
                "read_only": read_only,
                "scopes": scopes,
                "project_ids": project_ids,
                "ttl_seconds": ttl_seconds,
            }
        )
        return self._request(
            "POST",
            "/tracker/v1/embed/tokens",
            json_body=body,
            ctx=(workspace, actor_header, actor_kind_header, session),
        )[1]

    def openapi(self) -> dict[str, Any]:
        return self._request("GET", "/tracker/v1/openapi.json", skip_context=True)[1]

    # ---- Transport -----------------------------------------------------------------------------------------------

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        extra_headers: dict[str, str] | None = None,
        write: bool = False,
        empty_ok: bool = False,
        accept_304: bool = False,
        skip_context: bool = False,
        idempotency_key: str | None = None,
        ctx: tuple[str | None, str | None, ActorKind | None, str | None] = (None, None, None, None),
    ) -> tuple[int, Any, str | None]:
        headers: dict[str, str] = {"Accept": "application/json", "Authorization": f"Bearer {self._key}"}
        if not skip_context:
            ws, act, kind, sess = ctx
            ws = ws if ws is not None else self._workspace
            act = act if act is not None else self._actor
            kind = kind if kind is not None else self._actor_kind
            sess = sess if sess is not None else self._session
            for name, value in (("workspace", ws), ("actor", act), ("session", sess)):
                if value and re.search(r"[^\x21-\x7e]", value):
                    raise ValueError(
                        f"{name} can only have the letters A-Z and a-z, digits and marks such as . _ : @ - "
                        "(put a name in another script in a title or a comment)."
                    )
            if ws:
                headers["AINS-Workspace"] = ws
            if act:
                headers["AINS-Actor"] = act
            if kind:
                headers["AINS-Actor-Kind"] = kind
            if sess:
                headers["AINS-Session"] = sess
        if extra_headers:
            headers.update(extra_headers)
        key = (idempotency_key or f"pm_{uuid.uuid4()}") if write else None
        if key:
            headers["Idempotency-Key"] = key

        def with_key(err: ProjectMateError) -> ProjectMateError:
            err.idempotency_key = key
            return err

        kwargs: dict[str, Any] = {"headers": headers, "timeout": httpx2.Timeout(self._timeout)}
        if params:
            kwargs["params"] = params
        if json_body is not None:
            kwargs["json"] = json_body

        url = f"{self._base}{path}"
        last: ProjectMateError | None = None
        for attempt in range(self._retries + 1):
            if attempt:
                self._sleep(self._delay(attempt, last))
            try:
                resp = self._client.request(method, url, **kwargs)
            except httpx2.TimeoutException:
                last = with_key(ConnectionError(f"No answer within {self._timeout} s.", 0, "timeout"))
                continue
            except httpx2.TransportError as exc:
                last = with_key(ConnectionError(f"Could not reach the API: {type(exc).__name__}.", 0, "connection_error"))
                continue

            rid = resp.headers.get("x-request-id")
            etag = resp.headers.get("etag")

            if accept_304 and resp.status_code == 304:
                return 304, None, etag
            if 200 <= resp.status_code < 300:
                if empty_ok and (resp.status_code == 204 or not resp.content):
                    return resp.status_code, None, etag
                try:
                    return resp.status_code, resp.json(), etag
                except ValueError as exc:
                    raise with_key(
                        InvalidResponseError(
                            f"The API answered {resp.status_code} with a body that is not JSON.",
                            resp.status_code,
                            "invalid_response",
                            request_id=rid,
                        )
                    ) from exc

            try:
                raw = resp.json()
            except ValueError:
                raw = {}
            err = raw.get("error", {}) if isinstance(raw, dict) else {}
            if not isinstance(err, dict):
                err = {}
            code = err.get("code") if isinstance(err.get("code"), str) else f"http_{resp.status_code}"
            detail = err.get("detail") if isinstance(err.get("detail"), str) else None
            data = err.get("data") if isinstance(err.get("data"), dict) else None
            msg = err.get("message") if isinstance(err.get("message"), str) else f"HTTP {resp.status_code}"
            req_id = rid or (err.get("request_id") if isinstance(err.get("request_id"), str) else None)

            cls = _classify(resp.status_code, code, detail, msg)
            last = with_key(cls(msg, resp.status_code, code, detail, data, req_id))
            last.retry_after = _retry_after(resp.headers.get("retry-after"), data.get("retry_after") if data else None)
            if not _retryable(last):
                raise last
            # a limit that outlasts every retry left (a day's calls used up): say so now, not after minutes of waiting
            if resp.status_code == 429 and (last.retry_after or 0) > self._max_delay * (self._retries - attempt) + 1:
                raise last

        assert last is not None
        raise last

    def _delay(self, attempt: int, last: ProjectMateError | None) -> float:
        if last is not None and last.retry_after is not None:
            return min(last.retry_after, self._max_delay)
        base = min(8.0, 0.5 * (2 ** (attempt - 1)))
        return min(self._max_delay, base + random.uniform(0.0, 0.1))
