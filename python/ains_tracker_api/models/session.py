from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.session_kind import SessionKind
from ..models.session_state import SessionState
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.session_holds_item import SessionHoldsItem


T = TypeVar("T", bound="Session")


@_attrs_define
class Session:
    """
    Attributes:
        id (str):
        actor (str):
        kind (SessionKind):
        state (SessionState):
        first_seen (datetime.datetime | Unset):
        last_seen (datetime.datetime | Unset):
        label (str | Unset):
        holds (list[SessionHoldsItem] | Unset):
    """

    id: str
    actor: str
    kind: SessionKind
    state: SessionState
    first_seen: datetime.datetime | Unset = UNSET
    last_seen: datetime.datetime | Unset = UNSET
    label: str | Unset = UNSET
    holds: list[SessionHoldsItem] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        actor = self.actor

        kind = self.kind.value

        state = self.state.value

        first_seen: str | Unset = UNSET
        if not isinstance(self.first_seen, Unset):
            first_seen = self.first_seen.isoformat()

        last_seen: str | Unset = UNSET
        if not isinstance(self.last_seen, Unset):
            last_seen = self.last_seen.isoformat()

        label = self.label

        holds: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.holds, Unset):
            holds = []
            for holds_item_data in self.holds:
                holds_item = holds_item_data.to_dict()
                holds.append(holds_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "actor": actor,
                "kind": kind,
                "state": state,
            }
        )
        if first_seen is not UNSET:
            field_dict["first_seen"] = first_seen
        if last_seen is not UNSET:
            field_dict["last_seen"] = last_seen
        if label is not UNSET:
            field_dict["label"] = label
        if holds is not UNSET:
            field_dict["holds"] = holds

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.session_holds_item import SessionHoldsItem

        d = dict(src_dict)
        id = d.pop("id")

        actor = d.pop("actor")

        kind = SessionKind(d.pop("kind"))

        state = SessionState(d.pop("state"))

        _first_seen = d.pop("first_seen", UNSET)
        first_seen: datetime.datetime | Unset
        if isinstance(_first_seen, Unset):
            first_seen = UNSET
        else:
            first_seen = datetime.datetime.fromisoformat(_first_seen)

        _last_seen = d.pop("last_seen", UNSET)
        last_seen: datetime.datetime | Unset
        if isinstance(_last_seen, Unset):
            last_seen = UNSET
        else:
            last_seen = datetime.datetime.fromisoformat(_last_seen)

        label = d.pop("label", UNSET)

        _holds = d.pop("holds", UNSET)
        holds: list[SessionHoldsItem] | Unset = UNSET
        if _holds is not UNSET:
            holds = []
            for holds_item_data in _holds:
                holds_item = SessionHoldsItem.from_dict(holds_item_data)

                holds.append(holds_item)

        session = cls(
            id=id,
            actor=actor,
            kind=kind,
            state=state,
            first_seen=first_seen,
            last_seen=last_seen,
            label=label,
            holds=holds,
        )

        session.additional_properties = d
        return session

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
