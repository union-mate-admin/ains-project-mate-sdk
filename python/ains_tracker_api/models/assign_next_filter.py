from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..models.assign_next_filter_priority_order_item import (
    AssignNextFilterPriorityOrderItem,
)
from ..models.assign_next_filter_status_type_0 import AssignNextFilterStatusType0
from ..models.assign_next_filter_status_type_1_item import (
    AssignNextFilterStatusType1Item,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="AssignNextFilter")


@_attrs_define
class AssignNextFilter:
    """
    Attributes:
        status (AssignNextFilterStatusType0 | list[AssignNextFilterStatusType1Item] | Unset):
        tag (str | Unset):
        exclude_tags (list[str] | Unset):
        unblocked_only (bool | Unset):
        project_id (str | Unset):
        priority_order (list[AssignNextFilterPriorityOrderItem] | Unset):
    """

    status: (
        AssignNextFilterStatusType0 | list[AssignNextFilterStatusType1Item] | Unset
    ) = UNSET
    tag: str | Unset = UNSET
    exclude_tags: list[str] | Unset = UNSET
    unblocked_only: bool | Unset = UNSET
    project_id: str | Unset = UNSET
    priority_order: list[AssignNextFilterPriorityOrderItem] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        status: list[str] | str | Unset
        if isinstance(self.status, Unset):
            status = UNSET
        elif isinstance(self.status, AssignNextFilterStatusType0):
            status = self.status.value
        else:
            status = []
            for status_type_1_item_data in self.status:
                status_type_1_item = status_type_1_item_data.value
                status.append(status_type_1_item)

        tag = self.tag

        exclude_tags: list[str] | Unset = UNSET
        if not isinstance(self.exclude_tags, Unset):
            exclude_tags = self.exclude_tags

        unblocked_only = self.unblocked_only

        project_id = self.project_id

        priority_order: list[str] | Unset = UNSET
        if not isinstance(self.priority_order, Unset):
            priority_order = []
            for priority_order_item_data in self.priority_order:
                priority_order_item = priority_order_item_data.value
                priority_order.append(priority_order_item)

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if status is not UNSET:
            field_dict["status"] = status
        if tag is not UNSET:
            field_dict["tag"] = tag
        if exclude_tags is not UNSET:
            field_dict["exclude_tags"] = exclude_tags
        if unblocked_only is not UNSET:
            field_dict["unblocked_only"] = unblocked_only
        if project_id is not UNSET:
            field_dict["project_id"] = project_id
        if priority_order is not UNSET:
            field_dict["priority_order"] = priority_order

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)

        def _parse_status(
            data: object,
        ) -> (
            AssignNextFilterStatusType0 | list[AssignNextFilterStatusType1Item] | Unset
        ):
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                status_type_0 = AssignNextFilterStatusType0(data)

                return status_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, list):
                raise TypeError()
            status_type_1 = []
            _status_type_1 = data
            for status_type_1_item_data in _status_type_1:
                status_type_1_item = AssignNextFilterStatusType1Item(
                    status_type_1_item_data
                )

                status_type_1.append(status_type_1_item)

            return status_type_1

        status = _parse_status(d.pop("status", UNSET))

        tag = d.pop("tag", UNSET)

        exclude_tags = cast(list[str], d.pop("exclude_tags", UNSET))

        unblocked_only = d.pop("unblocked_only", UNSET)

        project_id = d.pop("project_id", UNSET)

        _priority_order = d.pop("priority_order", UNSET)
        priority_order: list[AssignNextFilterPriorityOrderItem] | Unset = UNSET
        if _priority_order is not UNSET:
            priority_order = []
            for priority_order_item_data in _priority_order:
                priority_order_item = AssignNextFilterPriorityOrderItem(
                    priority_order_item_data
                )

                priority_order.append(priority_order_item)

        assign_next_filter = cls(
            status=status,
            tag=tag,
            exclude_tags=exclude_tags,
            unblocked_only=unblocked_only,
            project_id=project_id,
            priority_order=priority_order,
        )

        return assign_next_filter
