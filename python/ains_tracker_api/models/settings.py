from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.settings_takeover import SettingsTakeover
from ..types import UNSET, Unset

T = TypeVar("T", bound="Settings")


@_attrs_define
class Settings:
    """
    Attributes:
        require_assignment (bool | Unset): When true, a content write on an item is refused (412) unless the caller
            holds it.
        require_review (bool | Unset): When true, an agent cannot move an item directly to done (403 review_required);
            it submits to in_review for a person to approve.
        takeover (SettingsTakeover | Unset): `stale_only` (the default): an active lease is taken only by who assigned
            it, by its holder, or by a person; a stale one by anybody. `open`: anyone.
    """

    require_assignment: bool | Unset = UNSET
    require_review: bool | Unset = UNSET
    takeover: SettingsTakeover | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        require_assignment = self.require_assignment

        require_review = self.require_review

        takeover: str | Unset = UNSET
        if not isinstance(self.takeover, Unset):
            takeover = self.takeover.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if require_assignment is not UNSET:
            field_dict["require_assignment"] = require_assignment
        if require_review is not UNSET:
            field_dict["require_review"] = require_review
        if takeover is not UNSET:
            field_dict["takeover"] = takeover

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        require_assignment = d.pop("require_assignment", UNSET)

        require_review = d.pop("require_review", UNSET)

        _takeover = d.pop("takeover", UNSET)
        takeover: SettingsTakeover | Unset
        if isinstance(_takeover, Unset):
            takeover = UNSET
        else:
            takeover = SettingsTakeover(_takeover)

        settings = cls(
            require_assignment=require_assignment,
            require_review=require_review,
            takeover=takeover,
        )

        settings.additional_properties = d
        return settings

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
