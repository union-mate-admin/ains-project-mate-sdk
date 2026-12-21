from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.embed_session import EmbedSession
from ...models.error import Error
from ...models.new_embed_session import NewEmbedSession
from ...types import Response


def _get_kwargs(
    *,
    body: NewEmbedSession,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/tracker/v1/embed/session",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> EmbedSession | Error | None:
    if response.status_code == 201:
        response_201 = EmbedSession.from_dict(response.json())

        return response_201

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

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
) -> Response[EmbedSession | Error]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: NewEmbedSession,
) -> Response[EmbedSession | Error]:
    """Open an embed session

     Called by the embedded board, not by your server: it needs no API key, only the token from
    `embed/tokens` as `Authorization: Bearer trk_em_...`. The token is used up (a second try is 409,
    detail `token_used`). Charged as one board session.

    Args:
        body (NewEmbedSession):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[EmbedSession | Error]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    body: NewEmbedSession,
) -> EmbedSession | Error | None:
    """Open an embed session

     Called by the embedded board, not by your server: it needs no API key, only the token from
    `embed/tokens` as `Authorization: Bearer trk_em_...`. The token is used up (a second try is 409,
    detail `token_used`). Charged as one board session.

    Args:
        body (NewEmbedSession):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        EmbedSession | Error
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: NewEmbedSession,
) -> Response[EmbedSession | Error]:
    """Open an embed session

     Called by the embedded board, not by your server: it needs no API key, only the token from
    `embed/tokens` as `Authorization: Bearer trk_em_...`. The token is used up (a second try is 409,
    detail `token_used`). Charged as one board session.

    Args:
        body (NewEmbedSession):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[EmbedSession | Error]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: NewEmbedSession,
) -> EmbedSession | Error | None:
    """Open an embed session

     Called by the embedded board, not by your server: it needs no API key, only the token from
    `embed/tokens` as `Authorization: Bearer trk_em_...`. The token is used up (a second try is 409,
    detail `token_used`). Charged as one board session.

    Args:
        body (NewEmbedSession):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        EmbedSession | Error
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
