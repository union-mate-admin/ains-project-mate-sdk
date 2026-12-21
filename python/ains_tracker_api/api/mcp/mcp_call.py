from http import HTTPStatus
from typing import Any, cast

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.json_rpc_request import JsonRpcRequest
from ...models.mcp_call_ains_actor_kind import McpCallAINSActorKind
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: JsonRpcRequest,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: McpCallAINSActorKind | Unset = McpCallAINSActorKind.AGENT,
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

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/tracker/v1/mcp",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Any | Error | None:
    if response.status_code == 200:
        response_200 = cast(Any, None)
        return response_200

    if response.status_code == 202:
        response_202 = cast(Any, None)
        return response_202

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
) -> Response[Any | Error]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: JsonRpcRequest,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: McpCallAINSActorKind | Unset = McpCallAINSActorKind.AGENT,
) -> Response[Any | Error]:
    """Send an MCP message

     One JSON-RPC message of the MCP protocol (Streamable HTTP). The endpoint is stateless: there is no
    session id and no event stream, and `GET` and `DELETE` on it answer 405 with `Allow: POST`. A batch
    is refused (400). `initialize`, `ping`, `tools/list` and notifications are free; `resources/read`
    and every tool call are charged like the REST call they make; a tool that fails is not charged.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (McpCallAINSActorKind | Unset):  Default: McpCallAINSActorKind.AGENT.
        body (JsonRpcRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error]
    """

    kwargs = _get_kwargs(
        body=body,
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    body: JsonRpcRequest,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: McpCallAINSActorKind | Unset = McpCallAINSActorKind.AGENT,
) -> Any | Error | None:
    """Send an MCP message

     One JSON-RPC message of the MCP protocol (Streamable HTTP). The endpoint is stateless: there is no
    session id and no event stream, and `GET` and `DELETE` on it answer 405 with `Allow: POST`. A batch
    is refused (400). `initialize`, `ping`, `tools/list` and notifications are free; `resources/read`
    and every tool call are charged like the REST call they make; a tool that fails is not charged.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (McpCallAINSActorKind | Unset):  Default: McpCallAINSActorKind.AGENT.
        body (JsonRpcRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error
    """

    return sync_detailed(
        client=client,
        body=body,
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: JsonRpcRequest,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: McpCallAINSActorKind | Unset = McpCallAINSActorKind.AGENT,
) -> Response[Any | Error]:
    """Send an MCP message

     One JSON-RPC message of the MCP protocol (Streamable HTTP). The endpoint is stateless: there is no
    session id and no event stream, and `GET` and `DELETE` on it answer 405 with `Allow: POST`. A batch
    is refused (400). `initialize`, `ping`, `tools/list` and notifications are free; `resources/read`
    and every tool call are charged like the REST call they make; a tool that fails is not charged.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (McpCallAINSActorKind | Unset):  Default: McpCallAINSActorKind.AGENT.
        body (JsonRpcRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error]
    """

    kwargs = _get_kwargs(
        body=body,
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: JsonRpcRequest,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: McpCallAINSActorKind | Unset = McpCallAINSActorKind.AGENT,
) -> Any | Error | None:
    """Send an MCP message

     One JSON-RPC message of the MCP protocol (Streamable HTTP). The endpoint is stateless: there is no
    session id and no event stream, and `GET` and `DELETE` on it answer 405 with `Allow: POST`. A batch
    is refused (400). `initialize`, `ping`, `tools/list` and notifications are free; `resources/read`
    and every tool call are charged like the REST call they make; a tool that fails is not charged.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (McpCallAINSActorKind | Unset):  Default: McpCallAINSActorKind.AGENT.
        body (JsonRpcRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            ains_workspace=ains_workspace,
            ains_actor=ains_actor,
            ains_session=ains_session,
            ains_actor_kind=ains_actor_kind,
        )
    ).parsed
