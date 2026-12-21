from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.assignment_assignee_kind import AssignmentAssigneeKind
from ..models.assignment_state import AssignmentState
from ..types import UNSET, Unset

T = TypeVar("T", bound="Assignment")


@_attrs_define
class Assignment:
    """
    Attributes:
        assignee (str):
        assignee_kind (AssignmentAssigneeKind):
        assigned_by (str):
        assigned_at (datetime.datetime):
        lease_until (datetime.datetime):
        state (AssignmentState): `stale` once the lease lapsed: still shown, not yet free.
        grace_until (datetime.datetime): Until then `assign-next` skips a stale item; after it anyone may take it.
        session (str | Unset):
        note (str | Unset):
    """

    assignee: str
    assignee_kind: AssignmentAssigneeKind
    assigned_by: str
    assigned_at: datetime.datetime
    lease_until: datetime.datetime
    state: AssignmentState
    grace_until: datetime.datetime
    session: str | Unset = UNSET
    note: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        assignee = self.assignee

        assignee_kind = self.assignee_kind.value

        assigned_by = self.assigned_by

        assigned_at = self.assigned_at.isoformat()

        lease_until = self.lease_until.isoformat()

        state = self.state.value

        grace_until = self.grace_until.isoformat()

        session = self.session

        note = self.note

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "assignee": assignee,
                "assignee_kind": assignee_kind,
                "assigned_by": assigned_by,
                "assigned_at": assigned_at,
                "lease_until": lease_until,
                "state": state,
                "grace_until": grace_until,
            }
        )
        if session is not UNSET:
            field_dict["session"] = session
        if note is not UNSET:
            field_dict["note"] = note

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        assignee = d.pop("assignee")

        assignee_kind = AssignmentAssigneeKind(d.pop("assignee_kind"))

        assigned_by = d.pop("assigned_by")

        assigned_at = datetime.datetime.fromisoformat(d.pop("assigned_at"))

        lease_until = datetime.datetime.fromisoformat(d.pop("lease_until"))

        state = AssignmentState(d.pop("state"))

        grace_until = datetime.datetime.fromisoformat(d.pop("grace_until"))

        session = d.pop("session", UNSET)

        note = d.pop("note", UNSET)

        assignment = cls(
            assignee=assignee,
            assignee_kind=assignee_kind,
            assigned_by=assigned_by,
            assigned_at=assigned_at,
            lease_until=lease_until,
            state=state,
            grace_until=grace_until,
            session=session,
            note=note,
        )

        assignment.additional_properties = d
        return assignment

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
