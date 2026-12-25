from http import HTTPStatus
from typing import Any, cast

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.item_list import ItemList
from ...models.list_items_ains_actor_kind import ListItemsAINSActorKind
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    project_id: str | Unset = UNSET,
    status: str | Unset = UNSET,
    waiting_on: str | Unset = UNSET,
    priority: str | Unset = UNSET,
    assignee: str | Unset = UNSET,
    owner: str | Unset = UNSET,
    tag: str | Unset = UNSET,
    q: str | Unset = UNSET,
    limit: int | Unset = 50,
    cursor: str | Unset = UNSET,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: ListItemsAINSActorKind | Unset = ListItemsAINSActorKind.AGENT,
    if_none_match: str | Unset = UNSET,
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

    if not isinstance(if_none_match, Unset):
        headers["If-None-Match"] = if_none_match

    params: dict[str, Any] = {}

    params["project_id"] = project_id

    params["status"] = status

    params["waiting_on"] = waiting_on

    params["priority"] = priority

    params["assignee"] = assignee

    params["owner"] = owner

    params["tag"] = tag

    params["q"] = q

    params["limit"] = limit

    params["cursor"] = cursor

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/tracker/v1/items",
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Any | Error | ItemList | None:
    if response.status_code == 200:
        response_200 = ItemList.from_dict(response.json())

        return response_200

    if response.status_code == 304:
        response_304 = cast(Any, None)
        return response_304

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
) -> Response[Any | Error | ItemList]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    project_id: str | Unset = UNSET,
    status: str | Unset = UNSET,
    waiting_on: str | Unset = UNSET,
    priority: str | Unset = UNSET,
    assignee: str | Unset = UNSET,
    owner: str | Unset = UNSET,
    tag: str | Unset = UNSET,
    q: str | Unset = UNSET,
    limit: int | Unset = 50,
    cursor: str | Unset = UNSET,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: ListItemsAINSActorKind | Unset = ListItemsAINSActorKind.AGENT,
    if_none_match: str | Unset = UNSET,
) -> Response[Any | Error | ItemList]:
    """List items

    Args:
        project_id (str | Unset):
        status (str | Unset):
        waiting_on (str | Unset):
        priority (str | Unset):
        assignee (str | Unset):
        owner (str | Unset):
        tag (str | Unset):
        q (str | Unset):
        limit (int | Unset):  Default: 50.
        cursor (str | Unset):
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (ListItemsAINSActorKind | Unset):  Default: ListItemsAINSActorKind.AGENT.
        if_none_match (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | ItemList]
    """

    kwargs = _get_kwargs(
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
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
        if_none_match=if_none_match,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    project_id: str | Unset = UNSET,
    status: str | Unset = UNSET,
    waiting_on: str | Unset = UNSET,
    priority: str | Unset = UNSET,
    assignee: str | Unset = UNSET,
    owner: str | Unset = UNSET,
    tag: str | Unset = UNSET,
    q: str | Unset = UNSET,
    limit: int | Unset = 50,
    cursor: str | Unset = UNSET,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: ListItemsAINSActorKind | Unset = ListItemsAINSActorKind.AGENT,
    if_none_match: str | Unset = UNSET,
) -> Any | Error | ItemList | None:
    """List items

    Args:
        project_id (str | Unset):
        status (str | Unset):
        waiting_on (str | Unset):
        priority (str | Unset):
        assignee (str | Unset):
        owner (str | Unset):
        tag (str | Unset):
        q (str | Unset):
        limit (int | Unset):  Default: 50.
        cursor (str | Unset):
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (ListItemsAINSActorKind | Unset):  Default: ListItemsAINSActorKind.AGENT.
        if_none_match (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | ItemList
    """

    return sync_detailed(
        client=client,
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
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
        if_none_match=if_none_match,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    project_id: str | Unset = UNSET,
    status: str | Unset = UNSET,
    waiting_on: str | Unset = UNSET,
    priority: str | Unset = UNSET,
    assignee: str | Unset = UNSET,
    owner: str | Unset = UNSET,
    tag: str | Unset = UNSET,
    q: str | Unset = UNSET,
    limit: int | Unset = 50,
    cursor: str | Unset = UNSET,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: ListItemsAINSActorKind | Unset = ListItemsAINSActorKind.AGENT,
    if_none_match: str | Unset = UNSET,
) -> Response[Any | Error | ItemList]:
    """List items

    Args:
        project_id (str | Unset):
        status (str | Unset):
        waiting_on (str | Unset):
        priority (str | Unset):
        assignee (str | Unset):
        owner (str | Unset):
        tag (str | Unset):
        q (str | Unset):
        limit (int | Unset):  Default: 50.
        cursor (str | Unset):
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (ListItemsAINSActorKind | Unset):  Default: ListItemsAINSActorKind.AGENT.
        if_none_match (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | ItemList]
    """

    kwargs = _get_kwargs(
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
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
        if_none_match=if_none_match,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    project_id: str | Unset = UNSET,
    status: str | Unset = UNSET,
    waiting_on: str | Unset = UNSET,
    priority: str | Unset = UNSET,
    assignee: str | Unset = UNSET,
    owner: str | Unset = UNSET,
    tag: str | Unset = UNSET,
    q: str | Unset = UNSET,
    limit: int | Unset = 50,
    cursor: str | Unset = UNSET,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: ListItemsAINSActorKind | Unset = ListItemsAINSActorKind.AGENT,
    if_none_match: str | Unset = UNSET,
) -> Any | Error | ItemList | None:
    """List items

    Args:
        project_id (str | Unset):
        status (str | Unset):
        waiting_on (str | Unset):
        priority (str | Unset):
        assignee (str | Unset):
        owner (str | Unset):
        tag (str | Unset):
        q (str | Unset):
        limit (int | Unset):  Default: 50.
        cursor (str | Unset):
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (ListItemsAINSActorKind | Unset):  Default: ListItemsAINSActorKind.AGENT.
        if_none_match (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | ItemList
    """

    return (
        await asyncio_detailed(
            client=client,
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
            ains_workspace=ains_workspace,
            ains_actor=ains_actor,
            ains_session=ains_session,
            ains_actor_kind=ains_actor_kind,
            if_none_match=if_none_match,
        )
    ).parsed
