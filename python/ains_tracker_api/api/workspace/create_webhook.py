from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.create_webhook_ains_actor_kind import CreateWebhookAINSActorKind
from ...models.error import Error
from ...models.new_webhook import NewWebhook
from ...models.webhook_response import WebhookResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: NewWebhook,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: CreateWebhookAINSActorKind
    | Unset = CreateWebhookAINSActorKind.AGENT,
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
        "url": "/tracker/v1/workspace/webhooks",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Error | WebhookResponse | None:
    if response.status_code == 201:
        response_201 = WebhookResponse.from_dict(response.json())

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
) -> Response[Error | WebhookResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: NewWebhook,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: CreateWebhookAINSActorKind
    | Unset = CreateWebhookAINSActorKind.AGENT,
    idempotency_key: str | Unset = UNSET,
) -> Response[Error | WebhookResponse]:
    """Create a workspace webhook

     Registers an outbound HTTPS webhook (up to 5 per workspace). The `whsec_...` signing secret is
    returned once in this answer.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (CreateWebhookAINSActorKind | Unset):  Default:
            CreateWebhookAINSActorKind.AGENT.
        idempotency_key (str | Unset):
        body (NewWebhook):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | WebhookResponse]
    """

    kwargs = _get_kwargs(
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
    *,
    client: AuthenticatedClient | Client,
    body: NewWebhook,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: CreateWebhookAINSActorKind
    | Unset = CreateWebhookAINSActorKind.AGENT,
    idempotency_key: str | Unset = UNSET,
) -> Error | WebhookResponse | None:
    """Create a workspace webhook

     Registers an outbound HTTPS webhook (up to 5 per workspace). The `whsec_...` signing secret is
    returned once in this answer.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (CreateWebhookAINSActorKind | Unset):  Default:
            CreateWebhookAINSActorKind.AGENT.
        idempotency_key (str | Unset):
        body (NewWebhook):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | WebhookResponse
    """

    return sync_detailed(
        client=client,
        body=body,
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: NewWebhook,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: CreateWebhookAINSActorKind
    | Unset = CreateWebhookAINSActorKind.AGENT,
    idempotency_key: str | Unset = UNSET,
) -> Response[Error | WebhookResponse]:
    """Create a workspace webhook

     Registers an outbound HTTPS webhook (up to 5 per workspace). The `whsec_...` signing secret is
    returned once in this answer.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (CreateWebhookAINSActorKind | Unset):  Default:
            CreateWebhookAINSActorKind.AGENT.
        idempotency_key (str | Unset):
        body (NewWebhook):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | WebhookResponse]
    """

    kwargs = _get_kwargs(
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
    *,
    client: AuthenticatedClient | Client,
    body: NewWebhook,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: CreateWebhookAINSActorKind
    | Unset = CreateWebhookAINSActorKind.AGENT,
    idempotency_key: str | Unset = UNSET,
) -> Error | WebhookResponse | None:
    """Create a workspace webhook

     Registers an outbound HTTPS webhook (up to 5 per workspace). The `whsec_...` signing secret is
    returned once in this answer.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (CreateWebhookAINSActorKind | Unset):  Default:
            CreateWebhookAINSActorKind.AGENT.
        idempotency_key (str | Unset):
        body (NewWebhook):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | WebhookResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            ains_workspace=ains_workspace,
            ains_actor=ains_actor,
            ains_session=ains_session,
            ains_actor_kind=ains_actor_kind,
            idempotency_key=idempotency_key,
        )
    ).parsed
