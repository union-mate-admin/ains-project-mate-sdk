from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.embed_token import EmbedToken
from ...models.error import Error
from ...models.mint_embed_token_ains_actor_kind import MintEmbedTokenAINSActorKind
from ...models.new_embed_token import NewEmbedToken
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: NewEmbedToken,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: MintEmbedTokenAINSActorKind
    | Unset = MintEmbedTokenAINSActorKind.AGENT,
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
        "url": "/tracker/v1/embed/tokens",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> EmbedToken | Error | None:
    if response.status_code == 201:
        response_201 = EmbedToken.from_dict(response.json())

        return response_201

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
) -> Response[EmbedToken | Error]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: NewEmbedToken,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: MintEmbedTokenAINSActorKind
    | Unset = MintEmbedTokenAINSActorKind.AGENT,
) -> Response[EmbedToken | Error]:
    """Mint an embed token

     Call this from YOUR server, with your API key, when a page of yours needs a board. The token is
    short-lived and works once; it does not carry your key. The origin must be on the allow-list for
    this key (set it in the console), otherwise the answer is 403 with detail `origin_not_allowed`. A
    read-only key can only mint `read_only` tokens (403, detail `read_only`). A live key needs the App
    plan (403, detail `plan_no_embed`); test keys work on every plan. Charged as a read.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (MintEmbedTokenAINSActorKind | Unset):  Default:
            MintEmbedTokenAINSActorKind.AGENT.
        body (NewEmbedToken):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[EmbedToken | Error]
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
    body: NewEmbedToken,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: MintEmbedTokenAINSActorKind
    | Unset = MintEmbedTokenAINSActorKind.AGENT,
) -> EmbedToken | Error | None:
    """Mint an embed token

     Call this from YOUR server, with your API key, when a page of yours needs a board. The token is
    short-lived and works once; it does not carry your key. The origin must be on the allow-list for
    this key (set it in the console), otherwise the answer is 403 with detail `origin_not_allowed`. A
    read-only key can only mint `read_only` tokens (403, detail `read_only`). A live key needs the App
    plan (403, detail `plan_no_embed`); test keys work on every plan. Charged as a read.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (MintEmbedTokenAINSActorKind | Unset):  Default:
            MintEmbedTokenAINSActorKind.AGENT.
        body (NewEmbedToken):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        EmbedToken | Error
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
    body: NewEmbedToken,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: MintEmbedTokenAINSActorKind
    | Unset = MintEmbedTokenAINSActorKind.AGENT,
) -> Response[EmbedToken | Error]:
    """Mint an embed token

     Call this from YOUR server, with your API key, when a page of yours needs a board. The token is
    short-lived and works once; it does not carry your key. The origin must be on the allow-list for
    this key (set it in the console), otherwise the answer is 403 with detail `origin_not_allowed`. A
    read-only key can only mint `read_only` tokens (403, detail `read_only`). A live key needs the App
    plan (403, detail `plan_no_embed`); test keys work on every plan. Charged as a read.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (MintEmbedTokenAINSActorKind | Unset):  Default:
            MintEmbedTokenAINSActorKind.AGENT.
        body (NewEmbedToken):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[EmbedToken | Error]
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
    body: NewEmbedToken,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: MintEmbedTokenAINSActorKind
    | Unset = MintEmbedTokenAINSActorKind.AGENT,
) -> EmbedToken | Error | None:
    """Mint an embed token

     Call this from YOUR server, with your API key, when a page of yours needs a board. The token is
    short-lived and works once; it does not carry your key. The origin must be on the allow-list for
    this key (set it in the console), otherwise the answer is 403 with detail `origin_not_allowed`. A
    read-only key can only mint `read_only` tokens (403, detail `read_only`). A live key needs the App
    plan (403, detail `plan_no_embed`); test keys work on every plan. Charged as a read.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (MintEmbedTokenAINSActorKind | Unset):  Default:
            MintEmbedTokenAINSActorKind.AGENT.
        body (NewEmbedToken):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        EmbedToken | Error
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
