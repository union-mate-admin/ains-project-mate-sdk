from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.assigned_op import AssignedOp
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.assignment import Assignment
    from ..models.handoff import Handoff
    from ..models.item import Item


T = TypeVar("T", bound="Assigned")


@_attrs_define
class Assigned:
    """
    Attributes:
        item (Item | Unset):
        assignment (Assignment | Unset):
        op (AssignedOp | Unset):
        handoff (Handoff | Unset):
    """

    item: Item | Unset = UNSET
    assignment: Assignment | Unset = UNSET
    op: AssignedOp | Unset = UNSET
    handoff: Handoff | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        item: dict[str, Any] | Unset = UNSET
        if not isinstance(self.item, Unset):
            item = self.item.to_dict()

        assignment: dict[str, Any] | Unset = UNSET
        if not isinstance(self.assignment, Unset):
            assignment = self.assignment.to_dict()

        op: str | Unset = UNSET
        if not isinstance(self.op, Unset):
            op = self.op.value

        handoff: dict[str, Any] | Unset = UNSET
        if not isinstance(self.handoff, Unset):
            handoff = self.handoff.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if item is not UNSET:
            field_dict["item"] = item
        if assignment is not UNSET:
            field_dict["assignment"] = assignment
        if op is not UNSET:
            field_dict["op"] = op
        if handoff is not UNSET:
            field_dict["handoff"] = handoff

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.assignment import Assignment
        from ..models.handoff import Handoff
        from ..models.item import Item

        d = dict(src_dict)
        _item = d.pop("item", UNSET)
        item: Item | Unset
        if isinstance(_item, Unset):
            item = UNSET
        else:
            item = Item.from_dict(_item)

        _assignment = d.pop("assignment", UNSET)
        assignment: Assignment | Unset
        if isinstance(_assignment, Unset):
            assignment = UNSET
        else:
            assignment = Assignment.from_dict(_assignment)

        _op = d.pop("op", UNSET)
        op: AssignedOp | Unset
        if isinstance(_op, Unset):
            op = UNSET
        else:
            op = AssignedOp(_op)

        _handoff = d.pop("handoff", UNSET)
        handoff: Handoff | Unset
        if isinstance(_handoff, Unset):
            handoff = UNSET
        else:
            handoff = Handoff.from_dict(_handoff)

        assigned = cls(
            item=item,
            assignment=assignment,
            op=op,
            handoff=handoff,
        )

        assigned.additional_properties = d
        return assigned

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
