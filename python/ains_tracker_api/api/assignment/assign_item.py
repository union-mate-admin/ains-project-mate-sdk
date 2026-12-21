from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.assign import Assign
from ...models.assign_item_ains_actor_kind import AssignItemAINSActorKind
from ...models.assigned import Assigned
from ...models.error import Error
from ...types import UNSET, Response, Unset


def _get_kwargs(
    id: str,
    *,
    body: Assign,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: AssignItemAINSActorKind | Unset = AssignItemAINSActorKind.AGENT,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(ains_workspace, Unset):
        headers["AINS-Workspace"] = ains_workspace

    if not isinstance(ains_actor, Unset):
        headers["AINS-Actor"] = ains_actor

    if not isinstance(ains_session, Unset):
        headers["AINS-Session"] = ains_session

    if not isinstance(ains_actor_kind, Unset):
        headers["AINS-Actor-Kind"] = str(ains_actor_kind)

    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/tracker/v1/items/{id}/assign".format(
            id=quote(str(id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Assigned | Error | None:
    if response.status_code == 200:
        response_200 = Assigned.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 402:
        response_402 = Error.from_dict(response.json())

        return response_402

    if response.status_code == 403:
        response_403 = Error.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = Error.from_dict(response.json())

        return response_409

    if response.status_code == 413:
        response_413 = Error.from_dict(response.json())

        return response_413

    if response.status_code == 415:
        response_415 = Error.from_dict(response.json())

        return response_415

    if response.status_code == 422:
        response_422 = Error.from_dict(response.json())

        return response_422

    if response.status_code == 429:
        response_429 = Error.from_dict(response.json())

        return response_429

    if response.status_code == 503:
        response_503 = Error.from_dict(response.json())

        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[Assigned | Error]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    body: Assign,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: AssignItemAINSActorKind | Unset = AssignItemAINSActorKind.AGENT,
    idempotency_key: str | Unset = UNSET,
) -> Response[Assigned | Error]:
    """Assign an item

     A self-assign is a claim. `takeover` takes an item someone else holds: with the default workspace
    setting `stale_only` only when its lease has lapsed, or when you assigned it, or when you are a
    person. A hand-over by the holder always works.

    Args:
        id (str):
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (AssignItemAINSActorKind | Unset):  Default:
            AssignItemAINSActorKind.AGENT.
        idempotency_key (str | Unset):
        body (Assign):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Assigned | Error]
    """

    kwargs = _get_kwargs(
        id=id,
        body=body,
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    body: Assign,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: AssignItemAINSActorKind | Unset = AssignItemAINSActorKind.AGENT,
    idempotency_key: str | Unset = UNSET,
) -> Assigned | Error | None:
    """Assign an item

     A self-assign is a claim. `takeover` takes an item someone else holds: with the default workspace
    setting `stale_only` only when its lease has lapsed, or when you assigned it, or when you are a
    person. A hand-over by the holder always works.

    Args:
        id (str):
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (AssignItemAINSActorKind | Unset):  Default:
            AssignItemAINSActorKind.AGENT.
        idempotency_key (str | Unset):
        body (Assign):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Assigned | Error
    """

    return sync_detailed(
        id=id,
        client=client,
        body=body,
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    body: Assign,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: AssignItemAINSActorKind | Unset = AssignItemAINSActorKind.AGENT,
    idempotency_key: str | Unset = UNSET,
) -> Response[Assigned | Error]:
    """Assign an item

     A self-assign is a claim. `takeover` takes an item someone else holds: with the default workspace
    setting `stale_only` only when its lease has lapsed, or when you assigned it, or when you are a
    person. A hand-over by the holder always works.

    Args:
        id (str):
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (AssignItemAINSActorKind | Unset):  Default:
            AssignItemAINSActorKind.AGENT.
        idempotency_key (str | Unset):
        body (Assign):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Assigned | Error]
    """

    kwargs = _get_kwargs(
        id=id,
        body=body,
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    body: Assign,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: AssignItemAINSActorKind | Unset = AssignItemAINSActorKind.AGENT,
    idempotency_key: str | Unset = UNSET,
) -> Assigned | Error | None:
    """Assign an item

     A self-assign is a claim. `takeover` takes an item someone else holds: with the default workspace
    setting `stale_only` only when its lease has lapsed, or when you assigned it, or when you are a
    person. A hand-over by the holder always works.

    Args:
        id (str):
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (AssignItemAINSActorKind | Unset):  Default:
            AssignItemAINSActorKind.AGENT.
        idempotency_key (str | Unset):
        body (Assign):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Assigned | Error
    """

    return (
        await asyncio_detailed(
            id=id,
            client=client,
            body=body,
            ains_workspace=ains_workspace,
            ains_actor=ains_actor,
            ains_session=ains_session,
            ains_actor_kind=ains_actor_kind,
            idempotency_key=idempotency_key,
        )
    ).parsed
