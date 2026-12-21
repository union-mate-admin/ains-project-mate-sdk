from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.history_entry_actor_kind import HistoryEntryActorKind
from ..models.history_entry_kind import HistoryEntryKind
from ..types import UNSET, Unset

T = TypeVar("T", bound="HistoryEntry")


@_attrs_define
class HistoryEntry:
    """
    Attributes:
        id (str):
        kind (HistoryEntryKind):
        at (datetime.datetime):
        actor (str):
        actor_kind (HistoryEntryActorKind):
        field (str | Unset):
        from_ (str | Unset):
        to (str | Unset):
        text (str | Unset):
        reason (str | Unset):
        session (str | Unset):
    """

    id: str
    kind: HistoryEntryKind
    at: datetime.datetime
    actor: str
    actor_kind: HistoryEntryActorKind
    field: str | Unset = UNSET
    from_: str | Unset = UNSET
    to: str | Unset = UNSET
    text: str | Unset = UNSET
    reason: str | Unset = UNSET
    session: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        kind = self.kind.value

        at = self.at.isoformat()

        actor = self.actor

        actor_kind = self.actor_kind.value

        field = self.field

        from_ = self.from_

        to = self.to

        text = self.text

        reason = self.reason

        session = self.session

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "kind": kind,
                "at": at,
                "actor": actor,
                "actor_kind": actor_kind,
            }
        )
        if field is not UNSET:
            field_dict["field"] = field
        if from_ is not UNSET:
            field_dict["from"] = from_
        if to is not UNSET:
            field_dict["to"] = to
        if text is not UNSET:
            field_dict["text"] = text
        if reason is not UNSET:
            field_dict["reason"] = reason
        if session is not UNSET:
            field_dict["session"] = session

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        id = d.pop("id")

        kind = HistoryEntryKind(d.pop("kind"))

        at = datetime.datetime.fromisoformat(d.pop("at"))

        actor = d.pop("actor")

        actor_kind = HistoryEntryActorKind(d.pop("actor_kind"))

        field = d.pop("field", UNSET)

        from_ = d.pop("from", UNSET)

        to = d.pop("to", UNSET)

        text = d.pop("text", UNSET)

        reason = d.pop("reason", UNSET)

        session = d.pop("session", UNSET)

        history_entry = cls(
            id=id,
            kind=kind,
            at=at,
            actor=actor,
            actor_kind=actor_kind,
            field=field,
            from_=from_,
            to=to,
            text=text,
            reason=reason,
            session=session,
        )

        history_entry.additional_properties = d
        return history_entry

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
