from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

from ..models.settings_patch_takeover import SettingsPatchTakeover
from ..types import UNSET, Unset

T = TypeVar("T", bound="SettingsPatch")


@_attrs_define
class SettingsPatch:
    """
    Attributes:
        require_assignment (bool | Unset):
        takeover (SettingsPatchTakeover | Unset):
        require_review (bool | Unset):
    """

    require_assignment: bool | Unset = UNSET
    takeover: SettingsPatchTakeover | Unset = UNSET
    require_review: bool | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        require_assignment = self.require_assignment

        takeover: str | Unset = UNSET
        if not isinstance(self.takeover, Unset):
            takeover = self.takeover.value

        require_review = self.require_review

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if require_assignment is not UNSET:
            field_dict["require_assignment"] = require_assignment
        if takeover is not UNSET:
            field_dict["takeover"] = takeover
        if require_review is not UNSET:
            field_dict["require_review"] = require_review

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        require_assignment = d.pop("require_assignment", UNSET)

        _takeover = d.pop("takeover", UNSET)
        takeover: SettingsPatchTakeover | Unset
        if isinstance(_takeover, Unset):
            takeover = UNSET
        else:
            takeover = SettingsPatchTakeover(_takeover)

        require_review = d.pop("require_review", UNSET)

        settings_patch = cls(
            require_assignment=require_assignment,
            takeover=takeover,
            require_review=require_review,
        )

        return settings_patch
