from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="Renew")


@_attrs_define
class Renew:
    """
    Attributes:
        lease_seconds (int | Unset):
    """

    lease_seconds: int | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        lease_seconds = self.lease_seconds

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if lease_seconds is not UNSET:
            field_dict["lease_seconds"] = lease_seconds

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        lease_seconds = d.pop("lease_seconds", UNSET)

        renew = cls(
            lease_seconds=lease_seconds,
        )

        return renew
