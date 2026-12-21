from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.list_webhooks_ains_actor_kind import ListWebhooksAINSActorKind
from ...models.webhook_list import WebhookList
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: ListWebhooksAINSActorKind
    | Unset = ListWebhooksAINSActorKind.AGENT,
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
        "method": "get",
        "url": "/tracker/v1/workspace/webhooks",
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Error | WebhookList | None:
    if response.status_code == 200:
        response_200 = WebhookList.from_dict(response.json())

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
) -> Response[Error | WebhookList]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: ListWebhooksAINSActorKind
    | Unset = ListWebhooksAINSActorKind.AGENT,
) -> Response[Error | WebhookList]:
    """List workspace webhooks

     Lists registered outbound HTTPS webhooks for this workspace. Signing secrets are omitted after
    creation.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (ListWebhooksAINSActorKind | Unset):  Default:
            ListWebhooksAINSActorKind.AGENT.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | WebhookList]
    """

    kwargs = _get_kwargs(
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
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: ListWebhooksAINSActorKind
    | Unset = ListWebhooksAINSActorKind.AGENT,
) -> Error | WebhookList | None:
    """List workspace webhooks

     Lists registered outbound HTTPS webhooks for this workspace. Signing secrets are omitted after
    creation.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (ListWebhooksAINSActorKind | Unset):  Default:
            ListWebhooksAINSActorKind.AGENT.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | WebhookList
    """

    return sync_detailed(
        client=client,
        ains_workspace=ains_workspace,
        ains_actor=ains_actor,
        ains_session=ains_session,
        ains_actor_kind=ains_actor_kind,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: ListWebhooksAINSActorKind
    | Unset = ListWebhooksAINSActorKind.AGENT,
) -> Response[Error | WebhookList]:
    """List workspace webhooks

     Lists registered outbound HTTPS webhooks for this workspace. Signing secrets are omitted after
    creation.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (ListWebhooksAINSActorKind | Unset):  Default:
            ListWebhooksAINSActorKind.AGENT.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | WebhookList]
    """

    kwargs = _get_kwargs(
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
    ains_workspace: str | Unset = "default",
    ains_actor: str | Unset = UNSET,
    ains_session: str | Unset = UNSET,
    ains_actor_kind: ListWebhooksAINSActorKind
    | Unset = ListWebhooksAINSActorKind.AGENT,
) -> Error | WebhookList | None:
    """List workspace webhooks

     Lists registered outbound HTTPS webhooks for this workspace. Signing secrets are omitted after
    creation.

    Args:
        ains_workspace (str | Unset):  Default: 'default'.
        ains_actor (str | Unset):
        ains_session (str | Unset):
        ains_actor_kind (ListWebhooksAINSActorKind | Unset):  Default:
            ListWebhooksAINSActorKind.AGENT.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | WebhookList
    """

    return (
        await asyncio_detailed(
            client=client,
            ains_workspace=ains_workspace,
            ains_actor=ains_actor,
            ains_session=ains_session,
            ains_actor_kind=ains_actor_kind,
        )
    ).parsed
