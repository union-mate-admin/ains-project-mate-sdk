import json
import unittest
from typing import Any

import httpx2

from ains_project_mate import (
    DEFAULT_BASE_URL,
    AssignedConflictError,
    AuthenticationError,
    BalanceEmptyError,
    ConflictError,
    ForbiddenError,
    IdempotencyConflictError,
    NotFoundError,
    PreconditionFailedError,
    ProjectMate,
    RateLimitError,
    VersionConflictError,
)
from ains_tracker_api.models.error_data import ErrorData
from ains_tracker_api.models.item import Item


class ProjectMateTest(unittest.TestCase):
    def test_defaults_secret_redaction_and_models(self) -> None:
        self.assertEqual(DEFAULT_BASE_URL, "https://projects.ai-no-te.io")
        with self.assertRaises(ValueError):
            ProjectMate("")
        with self.assertRaises(ValueError):
            ProjectMate("k", max_retries=-1)
        with self.assertRaises(ValueError):
            ProjectMate("k", timeout=0)
        with self.assertRaises(ValueError):
            ProjectMate("k", max_retry_delay=-1)

        with ProjectMate("ainsb_test_secret_123", base_url="https://projects.example") as pm:
            self.assertNotIn("ainsb_test_secret_123", repr(pm))
            for bad in ("", ".", "..", "APP/1", "APP%2F1", "APP 1", "APP-1\n"):
                with self.assertRaises(ValueError):
                    pm.get_item(bad)

        ed = ErrorData.from_dict({"current_version": 42})
        self.assertEqual(ed.current_version, 42)
        it = Item.from_dict(
            {
                "id": "APP-1",
                "key": "APP-1",
                "project_id": "APP",
                "title": "Hi",
                "status": "in_review",
                "priority": "high",
                "version": 123,
                "updated_by": "alice@example.com",
                "updated_by_kind": "person",
            }
        )
        self.assertEqual(it.updated_by, "alice@example.com")

    def test_id_that_cannot_be_a_header_is_refused_by_name(self) -> None:
        sent: list[Any] = []

        def handler(req: httpx2.Request) -> httpx2.Response:
            sent.append(req)
            return httpx2.Response(200, json={})

        client = httpx2.Client(transport=httpx2.MockTransport(handler))
        for name, value in (("actor", "山田"), ("workspace", "é"), ("session", "a b")):
            with self.assertRaisesRegex(ValueError, f"^{name} can only have"):
                ProjectMate("k", client=client, **{name: value}).list_projects()
        self.assertEqual(sent, [])

    def test_full_v1_v2_lifecycle(self) -> None:
        etag = '"v1"'
        recorded: list[tuple[str, str, dict[str, Any]]] = []

        def handler(req: httpx2.Request) -> httpx2.Response:
            nonlocal etag
            body = json.loads(req.content.decode()) if req.content else {}
            recorded.append((req.method, req.url.path, body))
            path = req.url.path

            if req.method == "GET" and path == "/tracker/v1/projects":
                return httpx2.Response(200, json={"projects": [{"id": "APP", "key": "APP", "name": "App Launch"}]})
            if req.method == "POST" and path == "/tracker/v1/projects":
                return httpx2.Response(201, json={"project": {"id": body["key"], "key": body["key"], "name": body["name"]}})
            if req.method == "POST" and path == "/tracker/v1/items":
                return httpx2.Response(
                    201,
                    json={
                        "item": {
                            "id": "APP-1",
                            "key": "APP-1",
                            "project_id": body["project_id"],
                            "title": body["title"],
                            "status": body.get("status", "backlog"),
                            "priority": body.get("priority", "medium"),
                            "links": body.get("links", []),
                            "version": 1,
                            "updated_by": req.headers.get("ains-actor"),
                            "updated_by_kind": req.headers.get("ains-actor-kind"),
                        }
                    },
                )
            if req.method == "GET" and path == "/tracker/v1/items":
                if req.headers.get("if-none-match") == etag:
                    return httpx2.Response(304, headers={"etag": etag})
                if req.url.params.get("cursor") == "p2":
                    return httpx2.Response(200, headers={"etag": etag}, json={"items": [{"id": "APP-2", "key": "APP-2", "project_id": "APP", "title": "Second", "status": "backlog", "priority": "low", "version": 1}]})
                out: dict[str, Any] = {"items": [{"id": "APP-1", "key": "APP-1", "project_id": "APP", "title": "First", "status": "backlog", "priority": "high", "version": 1}]}
                if req.url.params.get("limit") == "1":
                    out["next_cursor"] = "p2"
                return httpx2.Response(200, headers={"etag": etag}, json=out)
            if req.method == "GET" and path == "/tracker/v1/items/APP-1":
                return httpx2.Response(200, json={"item": {"id": "APP-1", "key": "APP-1", "project_id": "APP", "title": "First", "status": "in_review", "priority": "high", "version": 2}})
            if req.method == "PATCH" and path == "/tracker/v1/items/APP-1":
                etag = '"v2"'
                return httpx2.Response(200, json={"item": {"id": "APP-1", "key": "APP-1", "project_id": "APP", "title": "First", "status": body.get("status", "in_review"), "priority": "high", "version": 2}})
            if req.method == "DELETE" and path == "/tracker/v1/items/APP-1":
                return httpx2.Response(204)
            if req.method == "POST" and path == "/tracker/v1/items/assign-next":
                if body.get("filter", {}).get("tag") == "empty":
                    return httpx2.Response(204)
                return httpx2.Response(
                    200,
                    json={
                        "item": {"id": "APP-1", "key": "APP-1", "project_id": "APP", "title": "First", "status": "in_progress", "priority": "high", "version": 2},
                        "assignment": {"assignee": "worker-1", "session": "sess-1", "lease_until": "2026-12-21T10:00:00Z", "state": "active"},
                    },
                )
            if req.method == "POST" and path == "/tracker/v1/items/APP-1/assign":
                return httpx2.Response(200, json={"item": {"id": "APP-1", "version": 2}, "assignment": {"assignee": "worker-1", "state": "active"}})
            if req.method == "POST" and path == "/tracker/v1/items/APP-1/assign/renew":
                return httpx2.Response(200, json={"assignment": {"assignee": "worker-1", "state": "active"}})
            if req.method == "PATCH" and path == "/tracker/v1/items/APP-1/assign":
                return httpx2.Response(200, json={"assignment": {"assignee": "worker-1", "state": "active"}})
            if req.method == "DELETE" and path == "/tracker/v1/items/APP-1/assign":
                return httpx2.Response(204)
            if req.method == "POST" and path == "/tracker/v1/items/APP-1/comments":
                return httpx2.Response(201, json={"comment": {"id": "c1", "text": body["text"], "author": req.headers.get("ains-actor")}})
            if req.method == "GET" and path == "/tracker/v1/items/APP-1/comments":
                return httpx2.Response(200, json={"comments": [{"id": "c1", "text": "Ready", "author": "worker-1"}]})
            if req.method == "GET" and path == "/tracker/v1/items/APP-1/history":
                return httpx2.Response(200, json={"history": [{"id": "h1", "action": "created", "actor": "planner"}]})
            if req.method == "GET" and path == "/tracker/v1/sessions":
                return httpx2.Response(200, json={"sessions": [{"id": "sess-1", "actor": "worker-1", "state": "active", "items": ["APP-1"]}]})
            if req.method == "PATCH" and path == "/tracker/v1/sessions/sess-1":
                return httpx2.Response(200, json={"session": {"id": "sess-1", "label": body["label"], "state": "active"}})
            if req.method == "POST" and path == "/tracker/v1/sessions/sess-1/end":
                return httpx2.Response(200, json={"session": {"id": "sess-1", "state": "ended"}, "released": ["APP-1"]})
            if req.method == "DELETE" and path == "/tracker/v1/actors/worker-1/assignments":
                return httpx2.Response(200, json={"actor": "worker-1", "released": ["APP-1"]})
            if req.method == "GET" and path == "/tracker/v1/workspace/settings":
                return httpx2.Response(200, json={"settings": {"require_assignment": False, "require_review": True, "takeover": "stale_only"}})
            if req.method == "PATCH" and path == "/tracker/v1/workspace/settings":
                return httpx2.Response(200, json={"settings": {"require_assignment": False, "require_review": body["require_review"], "takeover": "stale_only"}})
            if req.method == "GET" and path == "/tracker/v1/workspace/webhooks":
                return httpx2.Response(200, json={"webhooks": [{"id": "wh_1", "url": "https://hooks.example/pm", "events": ["item.status_changed"], "enabled": True}]})
            if req.method == "POST" and path == "/tracker/v1/workspace/webhooks":
                return httpx2.Response(201, json={"webhook": {"id": "wh_1", "url": body["url"], "events": body["events"], "enabled": True, "secret": "whsec_demo"}})
            if req.method == "PATCH" and path == "/tracker/v1/workspace/webhooks/wh_1":
                return httpx2.Response(200, json={"webhook": {"id": "wh_1", "enabled": body["enabled"]}})
            if req.method == "DELETE" and path == "/tracker/v1/workspace/webhooks/wh_1":
                return httpx2.Response(204)
            if req.method == "GET" and path == "/tracker/v1/workspace/export":
                return httpx2.Response(200, json={"workspace": "team-py", "projects": [], "items": []})
            if req.method == "DELETE" and path == "/tracker/v1/workspace":
                return httpx2.Response(200, json={"deleted": True, "workspace": "team-py"})
            if req.method == "POST" and path == "/tracker/v1/embed/tokens":
                return httpx2.Response(201, json={"token": "trk_em_abc", "expires_at": "2026-12-21T10:02:00Z", "embed_id": "e0123456789abcdef"})
            if req.method == "GET" and path == "/tracker/v1/openapi.json":
                return httpx2.Response(200, json={"openapi": "3.1.0", "info": {"title": "Project Mate"}})
            return httpx2.Response(404, json={"error": {"code": "not_found", "message": "Unknown"}})

        mock_client = httpx2.Client(base_url="https://projects.example", transport=httpx2.MockTransport(handler))
        pm = ProjectMate("ainsb_test_key", base_url="https://projects.example", workspace="team-py", actor="planner", actor_kind="person", client=mock_client)

        self.assertEqual(len(pm.list_projects()["projects"]), 1)
        self.assertEqual(pm.create_project("APP", "App Launch")["project"]["key"], "APP")

        created = pm.create_item(
            "Ship v2",
            project_id="APP",
            priority="high",
            links=[{"label": "PR #42", "url": "https://github.com/union-mate/ains-project-mate-sdk/pull/42"}],
        )["item"]
        self.assertEqual(created["updated_by"], "planner")
        self.assertEqual(len(created["links"]), 1)

        p1 = pm.list_items(project_id="APP")
        self.assertTrue(p1["modified"])
        self.assertEqual(p1["etag"], '"v1"')
        p2 = pm.list_items(project_id="APP", if_none_match=p1["etag"])
        self.assertFalse(p2["modified"])

        self.assertEqual([x["id"] for x in pm.iter_items(project_id="APP", limit=1)], ["APP-1", "APP-2"])

        agent = pm.with_context(actor="worker-1", actor_kind="agent", session="sess-1")
        taken = agent.assign_next(filter={"project_id": "APP", "unblocked_only": True, "exclude_tags": ["human-only"]})
        assert taken is not None
        self.assertEqual(taken["item"]["id"], "APP-1")
        self.assertIsNone(agent.assign_next(filter={"tag": "empty"}))

        agent.renew_assignment("APP-1", lease_seconds=600)
        agent.set_handoff_note("APP-1", "Ready for QA")
        updated = agent.update_item("APP-1", expected_version=1, status="in_review")["item"]
        self.assertEqual(updated["status"], "in_review")
        agent.release_item("APP-1")
        agent.assign_item("APP-1")

        self.assertEqual(agent.add_comment("APP-1", "Pushed preview")["comment"]["author"], "worker-1")
        self.assertEqual(len(pm.list_comments("APP-1")["comments"]), 1)
        self.assertEqual(len(pm.list_history("APP-1", order="asc")["history"]), 1)

        self.assertEqual(len(pm.list_sessions()["sessions"]), 1)
        pm.label_session("sess-1", "Nightly")
        self.assertEqual(pm.end_session("sess-1", mode="release")["released"], ["APP-1"])
        self.assertEqual(pm.release_actor_assignments("worker-1")["released"], ["APP-1"])

        self.assertTrue(pm.set_settings(require_review=True)["settings"]["require_review"])
        self.assertTrue(pm.get_settings()["settings"]["require_review"])
        wh = pm.create_webhook("https://hooks.example/pm", events=["item.status_changed"])["webhook"]
        self.assertEqual(wh["id"], "wh_1")
        self.assertEqual(len(pm.list_webhooks()["webhooks"]), 1)
        self.assertFalse(pm.update_webhook("wh_1", enabled=False)["webhook"]["enabled"])
        pm.delete_webhook("wh_1")

        tok = pm.mint_embed_token(
            "https://dev-brain.ai-no-te.io",
            actor="alice@example.com",
            actor_kind="person",
            scopes=["items:read", "comments:create"],
            project_ids=["APP"],
        )
        self.assertEqual(tok["token"], "trk_em_abc")
        embed_body = [b for _, p, b in recorded if p == "/tracker/v1/embed/tokens"][0]
        self.assertEqual(embed_body["scopes"], ["items:read", "comments:create"])
        self.assertEqual(embed_body["project_ids"], ["APP"])

        self.assertEqual(pm.export_workspace()["workspace"], "team-py")
        self.assertEqual(pm.get_item("APP-1")["item"]["id"], "APP-1")
        pm.remove_item("APP-1", expected_version=2)
        self.assertEqual(pm.openapi()["info"]["title"], "Project Mate")
        self.assertTrue(pm.delete_workspace()["deleted"])

    def test_a_429_that_outlasts_the_retries_is_raised_at_once(self) -> None:
        for after, want_calls, want_waits in (("36000", 1, []), ("61", 3, [60.0, 60.0])):
            calls: list[int] = []
            waits: list[float] = []

            def handler(request: httpx2.Request, after: str = after, calls: list[int] = calls) -> httpx2.Response:
                calls.append(1)
                return httpx2.Response(429, headers={"retry-after": after}, json={"error": {"code": "rate_limited", "message": "Used up."}})

            pm = ProjectMate(
                "ainsb_test_mock",
                base_url="https://projects.example",
                client=httpx2.Client(base_url="https://projects.example", transport=httpx2.MockTransport(handler)),
                sleep=waits.append,
                max_retries=2,
            )
            with self.assertRaises(RateLimitError) as ctx:
                pm.list_projects()
            self.assertEqual(ctx.exception.retry_after, float(after))
            self.assertEqual((len(calls), waits), (want_calls, want_waits))

    def test_retries_errors_and_bare_client_prefix(self) -> None:
        seen_keys: list[str] = []
        calls = 0

        def retry_handler(request: httpx2.Request) -> httpx2.Response:
            nonlocal calls
            calls += 1
            ik = request.headers.get("idempotency-key")
            if ik:
                seen_keys.append(ik)
            if calls == 1:
                return httpx2.Response(429, headers={"retry-after": "0"}, json={"error": {"code": "rate_limited", "message": "Slow down."}})
            if calls == 2:
                return httpx2.Response(409, json={"error": {"code": "conflict", "detail": "in_progress", "message": "Running."}})
            return httpx2.Response(201, json={"project": {"id": "RET", "key": "RET", "name": "Retried"}})

        pm = ProjectMate(
            "ainsb_test_mock",
            base_url="https://projects.example",
            client=httpx2.Client(base_url="https://projects.example", transport=httpx2.MockTransport(retry_handler)),
            sleep=lambda _: None,
            max_retries=2,
        )
        res = pm.create_project("RET", "Retried")
        self.assertEqual(res["project"]["key"], "RET")
        self.assertEqual(calls, 3)
        self.assertEqual(len(seen_keys), 3)
        self.assertEqual(len(set(seen_keys)), 1)

        def err_client(status: int, error: dict[str, Any], headers: dict[str, str] | None = None) -> ProjectMate:
            return ProjectMate(
                "ainsb_test_mock",
                base_url="https://projects.example",
                max_retries=0,
                sleep=lambda _: None,
                client=httpx2.Client(
                    base_url="https://projects.example",
                    transport=httpx2.MockTransport(lambda _: httpx2.Response(status, headers=headers or {}, json={"error": error})),
                ),
            )

        with self.assertRaises(AuthenticationError):
            err_client(401, {"code": "invalid_key", "message": "Bad key."}).list_projects()
        with self.assertRaises(BalanceEmptyError):
            err_client(402, {"code": "balance_empty", "message": "Empty."}).list_projects()
        with self.assertRaises(ForbiddenError):
            err_client(403, {"code": "forbidden", "detail": "review_required", "message": "Use in_review."}).list_projects()
        with self.assertRaises(NotFoundError):
            err_client(404, {"code": "not_found", "message": "Missing."}).get_item("APP-99")
        with self.assertRaises(PreconditionFailedError):
            err_client(412, {"code": "precondition_failed", "detail": "assignment_required", "message": "Hold first."}).list_projects()
        with self.assertRaises(RateLimitError) as ctx_429:
            err_client(429, {"code": "rate_limited", "message": "Busy."}, {"retry-after": "2"}).list_projects()
        self.assertEqual(ctx_429.exception.retry_after, 2.0)
        with self.assertRaises(VersionConflictError) as ctx_ver:
            err_client(409, {"code": "version_conflict", "detail": "stale", "data": {"current_version": 42}, "message": "Stale."}).update_item("APP-1", expected_version=1)
        self.assertEqual(ctx_ver.exception.current_version, 42)
        with self.assertRaises(AssignedConflictError) as ctx_asg:
            err_client(409, {"code": "conflict", "detail": "assigned", "data": {"holder": "w1", "session": "s1"}, "message": "Held."}).update_item("APP-1", expected_version=1)
        self.assertEqual(ctx_asg.exception.holder, "w1")
        with self.assertRaises(ConflictError) as dup_ctx:
            err_client(409, {"code": "conflict", "detail": "key_taken", "message": "Project key already exists."}).create_project("DUP", "Dup")
        self.assertNotIsInstance(dup_ctx.exception, IdempotencyConflictError)
        with self.assertRaises(IdempotencyConflictError):
            err_client(409, {"code": "conflict", "detail": "key_taken", "message": "Idempotency-Key reused."}).create_project("DUP", "Dup")

        # Bare custom httpx2.Client without base_url preserves base_url path prefix + Accept header
        seen_urls: list[str] = []
        seen_accept: list[str] = []

        def bare_handler(req: httpx2.Request) -> httpx2.Response:
            seen_urls.append(str(req.url))
            seen_accept.append(req.headers.get("accept", ""))
            return httpx2.Response(200, json={"projects": []})

        bare = ProjectMate(
            "ainsb_test_mock",
            base_url="https://proxy.example/pm",
            client=httpx2.Client(transport=httpx2.MockTransport(bare_handler)),
        )
        self.assertEqual(bare.list_projects()["projects"], [])
        self.assertEqual(seen_urls, ["https://proxy.example/pm/tracker/v1/projects"])
        self.assertEqual(seen_accept, ["application/json"])

    def test_a_waiting_item_says_what_it_waits_for(self) -> None:
        bodies: list[Any] = []
        queries: list[Any] = []

        def handler(req: httpx2.Request) -> httpx2.Response:
            if req.method == "GET":
                queries.append(req.url.params.get("waiting_on"))
                return httpx2.Response(200, json={"items": []})
            body = json.loads(req.content)
            bodies.append(body)
            return httpx2.Response(200, json={"item": {"id": "APP-1", **body}})

        pm = ProjectMate(
            "ainsb_test_key",
            base_url="https://projects.example",
            client=httpx2.Client(base_url="https://projects.example", transport=httpx2.MockTransport(handler)),
        )
        made = pm.create_item("Pick a name", status="waiting", waiting_on="person")["item"]
        self.assertEqual(made["waiting_on"], "person")
        pm.create_item("Plain")
        pm.update_item("APP-1", expected_version=1, waiting_on="problem")
        pm.update_item("APP-1", expected_version=2, waiting_on=None)
        pm.update_item("APP-1", expected_version=3, title="Named")
        self.assertEqual([b.get("waiting_on", "absent") for b in bodies], ["person", "absent", "problem", None, "absent"])
        pm.list_items(waiting_on="person")
        self.assertEqual(list(pm.iter_items(waiting_on="problem")), [])
        self.assertEqual(queries, ["person", "problem"])

        raw = {"id": "APP-1", "key": "APP-1", "project_id": "APP", "title": "Pick a name", "status": "waiting", "priority": "medium", "version": 1}
        it = Item.from_dict({**raw, "waiting_on": "person"})
        self.assertEqual(it.waiting_on, "person")
        self.assertEqual(it.to_dict()["waiting_on"], "person")
        self.assertNotIn("waiting_on", Item.from_dict(raw).to_dict())


if __name__ == "__main__":
    unittest.main()
