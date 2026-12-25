from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..models.new_embed_token_actor_kind import NewEmbedTokenActorKind
from ..types import UNSET, Unset

T = TypeVar("T", bound="NewEmbedToken")


@_attrs_define
class NewEmbedToken:
    """
    Attributes:
        origin (str): The page's origin, `https://app.example.com`: scheme, host and port, no path. It must be on the
            list you keep in the console for this key. Example: https://app.example.com.
        actor (str | Unset): Who the viewer is; left out: the `AINS-Actor` header.
        actor_kind (NewEmbedTokenActorKind | Unset):  Default: NewEmbedTokenActorKind.PERSON.
        read_only (bool | Unset): A viewer who can look but not change. A read-only key can only mint these. Default:
            False.
        scopes (list[str] | Unset): What the viewer may do besides reading: any of `items:create`, `items:update`,
            `items:status`, `items:delete`, `comments:create`, `assign:self`, `assign:takeover`, `projects:create`,
            `sessions:read`, `sessions:manage`. Left out, and without `read_only`: all of them but the two for sessions. An
            empty list: read only.
        project_ids (list[str] | Unset): The only projects the viewer can see or change, at most 20. Left out: every
            project in the workspace. A project that does not exist is not an error: the board opens empty.
        ttl_seconds (int | Unset): How long the token may still be used to open a session. It can be used once. Default:
            120.
    """

    origin: str
    actor: str | Unset = UNSET
    actor_kind: NewEmbedTokenActorKind | Unset = NewEmbedTokenActorKind.PERSON
    read_only: bool | Unset = False
    scopes: list[str] | Unset = UNSET
    project_ids: list[str] | Unset = UNSET
    ttl_seconds: int | Unset = 120

    def to_dict(self) -> dict[str, Any]:
        origin = self.origin

        actor = self.actor

        actor_kind: str | Unset = UNSET
        if not isinstance(self.actor_kind, Unset):
            actor_kind = self.actor_kind.value

        read_only = self.read_only

        scopes: list[str] | Unset = UNSET
        if not isinstance(self.scopes, Unset):
            scopes = self.scopes

        project_ids: list[str] | Unset = UNSET
        if not isinstance(self.project_ids, Unset):
            project_ids = self.project_ids

        ttl_seconds = self.ttl_seconds

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "origin": origin,
            }
        )
        if actor is not UNSET:
            field_dict["actor"] = actor
        if actor_kind is not UNSET:
            field_dict["actor_kind"] = actor_kind
        if read_only is not UNSET:
            field_dict["read_only"] = read_only
        if scopes is not UNSET:
            field_dict["scopes"] = scopes
        if project_ids is not UNSET:
            field_dict["project_ids"] = project_ids
        if ttl_seconds is not UNSET:
            field_dict["ttl_seconds"] = ttl_seconds

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        origin = d.pop("origin")

        actor = d.pop("actor", UNSET)

        _actor_kind = d.pop("actor_kind", UNSET)
        actor_kind: NewEmbedTokenActorKind | Unset
        if isinstance(_actor_kind, Unset):
            actor_kind = UNSET
        else:
            actor_kind = NewEmbedTokenActorKind(_actor_kind)

        read_only = d.pop("read_only", UNSET)

        scopes = cast(list[str], d.pop("scopes", UNSET))

        project_ids = cast(list[str], d.pop("project_ids", UNSET))

        ttl_seconds = d.pop("ttl_seconds", UNSET)

        new_embed_token = cls(
            origin=origin,
            actor=actor,
            actor_kind=actor_kind,
            read_only=read_only,
            scopes=scopes,
            project_ids=project_ids,
            ttl_seconds=ttl_seconds,
        )

        return new_embed_token
