from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.session_holds_item_state import SessionHoldsItemState
from ..types import UNSET, Unset

T = TypeVar("T", bound="SessionHoldsItem")


@_attrs_define
class SessionHoldsItem:
    """
    Attributes:
        item (str | Unset):
        lease_until (datetime.datetime | Unset):
        state (SessionHoldsItemState | Unset):
    """

    item: str | Unset = UNSET
    lease_until: datetime.datetime | Unset = UNSET
    state: SessionHoldsItemState | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        item = self.item

        lease_until: str | Unset = UNSET
        if not isinstance(self.lease_until, Unset):
            lease_until = self.lease_until.isoformat()

        state: str | Unset = UNSET
        if not isinstance(self.state, Unset):
            state = self.state.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if item is not UNSET:
            field_dict["item"] = item
        if lease_until is not UNSET:
            field_dict["lease_until"] = lease_until
        if state is not UNSET:
            field_dict["state"] = state

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        item = d.pop("item", UNSET)

        _lease_until = d.pop("lease_until", UNSET)
        lease_until: datetime.datetime | Unset
        if isinstance(_lease_until, Unset):
            lease_until = UNSET
        else:
            lease_until = datetime.datetime.fromisoformat(_lease_until)

        _state = d.pop("state", UNSET)
        state: SessionHoldsItemState | Unset
        if isinstance(_state, Unset):
            state = UNSET
        else:
            state = SessionHoldsItemState(_state)

        session_holds_item = cls(
            item=item,
            lease_until=lease_until,
            state=state,
        )

        session_holds_item.additional_properties = d
        return session_holds_item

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
