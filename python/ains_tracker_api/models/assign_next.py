from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.assign_next_filter import AssignNextFilter


T = TypeVar("T", bound="AssignNext")


@_attrs_define
class AssignNext:
    """
    Attributes:
        assignee (str | Unset):
        session (str | Unset):
        lease_seconds (int | Unset):
        filter_ (AssignNextFilter | Unset):
    """

    assignee: str | Unset = UNSET
    session: str | Unset = UNSET
    lease_seconds: int | Unset = UNSET
    filter_: AssignNextFilter | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        assignee = self.assignee

        session = self.session

        lease_seconds = self.lease_seconds

        filter_: dict[str, Any] | Unset = UNSET
        if not isinstance(self.filter_, Unset):
            filter_ = self.filter_.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if assignee is not UNSET:
            field_dict["assignee"] = assignee
        if session is not UNSET:
            field_dict["session"] = session
        if lease_seconds is not UNSET:
            field_dict["lease_seconds"] = lease_seconds
        if filter_ is not UNSET:
            field_dict["filter"] = filter_

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.assign_next_filter import AssignNextFilter

        d = dict(src_dict)
        assignee = d.pop("assignee", UNSET)

        session = d.pop("session", UNSET)

        lease_seconds = d.pop("lease_seconds", UNSET)

        _filter_ = d.pop("filter", UNSET)
        filter_: AssignNextFilter | Unset
        if isinstance(_filter_, Unset):
            filter_ = UNSET
        else:
            filter_ = AssignNextFilter.from_dict(_filter_)

        assign_next = cls(
            assignee=assignee,
            session=session,
            lease_seconds=lease_seconds,
            filter_=filter_,
        )

        return assign_next
