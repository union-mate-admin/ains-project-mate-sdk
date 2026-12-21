from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="Assign")


@_attrs_define
class Assign:
    """
    Attributes:
        assignee (str | Unset):
        session (str | Unset):
        lease_seconds (int | Unset):
        takeover (bool | Unset):
        reason (str | Unset):
        note (str | Unset):
    """

    assignee: str | Unset = UNSET
    session: str | Unset = UNSET
    lease_seconds: int | Unset = UNSET
    takeover: bool | Unset = UNSET
    reason: str | Unset = UNSET
    note: str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        assignee = self.assignee

        session = self.session

        lease_seconds = self.lease_seconds

        takeover = self.takeover

        reason = self.reason

        note = self.note

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if assignee is not UNSET:
            field_dict["assignee"] = assignee
        if session is not UNSET:
            field_dict["session"] = session
        if lease_seconds is not UNSET:
            field_dict["lease_seconds"] = lease_seconds
        if takeover is not UNSET:
            field_dict["takeover"] = takeover
        if reason is not UNSET:
            field_dict["reason"] = reason
        if note is not UNSET:
            field_dict["note"] = note

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        assignee = d.pop("assignee", UNSET)

        session = d.pop("session", UNSET)

        lease_seconds = d.pop("lease_seconds", UNSET)

        takeover = d.pop("takeover", UNSET)

        reason = d.pop("reason", UNSET)

        note = d.pop("note", UNSET)

        assign = cls(
            assignee=assignee,
            session=session,
            lease_seconds=lease_seconds,
            takeover=takeover,
            reason=reason,
            note=note,
        )

        return assign
