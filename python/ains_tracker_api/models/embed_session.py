from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="EmbedSession")


@_attrs_define
class EmbedSession:
    """
    Attributes:
        session (str): `trk_es_...`: send it as `Authorization: Bearer` on the routes the board uses.
        expires_at (datetime.datetime):
        workspace (str):
        actor (str):
        read_only (bool):
        scopes (list[str] | Unset):
        project_ids (list[str] | Unset):
    """

    session: str
    expires_at: datetime.datetime
    workspace: str
    actor: str
    read_only: bool
    scopes: list[str] | Unset = UNSET
    project_ids: list[str] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        session = self.session

        expires_at = self.expires_at.isoformat()

        workspace = self.workspace

        actor = self.actor

        read_only = self.read_only

        scopes: list[str] | Unset = UNSET
        if not isinstance(self.scopes, Unset):
            scopes = self.scopes

        project_ids: list[str] | Unset = UNSET
        if not isinstance(self.project_ids, Unset):
            project_ids = self.project_ids

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "session": session,
                "expires_at": expires_at,
                "workspace": workspace,
                "actor": actor,
                "read_only": read_only,
            }
        )
        if scopes is not UNSET:
            field_dict["scopes"] = scopes
        if project_ids is not UNSET:
            field_dict["project_ids"] = project_ids

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        session = d.pop("session")

        expires_at = datetime.datetime.fromisoformat(d.pop("expires_at"))

        workspace = d.pop("workspace")

        actor = d.pop("actor")

        read_only = d.pop("read_only")

        scopes = cast(list[str], d.pop("scopes", UNSET))

        project_ids = cast(list[str], d.pop("project_ids", UNSET))

        embed_session = cls(
            session=session,
            expires_at=expires_at,
            workspace=workspace,
            actor=actor,
            read_only=read_only,
            scopes=scopes,
            project_ids=project_ids,
        )

        embed_session.additional_properties = d
        return embed_session

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
