from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..models.item_patch_assignee_kind_type_0 import ItemPatchAssigneeKindType0
from ..models.item_patch_priority import ItemPatchPriority
from ..models.item_patch_status import ItemPatchStatus
from ..models.item_patch_waiting_on_type_0 import ItemPatchWaitingOnType0
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.item_patch_links_item import ItemPatchLinksItem


T = TypeVar("T", bound="ItemPatch")


@_attrs_define
class ItemPatch:
    """
    Attributes:
        expected_version (int):
        title (str | Unset):
        description (str | Unset):
        status (ItemPatchStatus | Unset):
        waiting_on (ItemPatchWaitingOnType0 | None | Unset): Only while the item is waiting; null clears it. It goes by
            itself when the item leaves waiting.
        priority (ItemPatchPriority | Unset):
        parent_id (None | str | Unset):
        linked_ids (list[str] | Unset):
        links (list[ItemPatchLinksItem] | Unset):
        tags (list[str] | Unset):
        due_date (None | str | Unset):
        assignee (None | str | Unset):
        assignee_kind (ItemPatchAssigneeKindType0 | None | Unset):
    """

    expected_version: int
    title: str | Unset = UNSET
    description: str | Unset = UNSET
    status: ItemPatchStatus | Unset = UNSET
    waiting_on: ItemPatchWaitingOnType0 | None | Unset = UNSET
    priority: ItemPatchPriority | Unset = UNSET
    parent_id: None | str | Unset = UNSET
    linked_ids: list[str] | Unset = UNSET
    links: list[ItemPatchLinksItem] | Unset = UNSET
    tags: list[str] | Unset = UNSET
    due_date: None | str | Unset = UNSET
    assignee: None | str | Unset = UNSET
    assignee_kind: ItemPatchAssigneeKindType0 | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        expected_version = self.expected_version

        title = self.title

        description = self.description

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value

        waiting_on: None | str | Unset
        if isinstance(self.waiting_on, Unset):
            waiting_on = UNSET
        elif isinstance(self.waiting_on, ItemPatchWaitingOnType0):
            waiting_on = self.waiting_on.value
        else:
            waiting_on = self.waiting_on

        priority: str | Unset = UNSET
        if not isinstance(self.priority, Unset):
            priority = self.priority.value

        parent_id: None | str | Unset
        if isinstance(self.parent_id, Unset):
            parent_id = UNSET
        else:
            parent_id = self.parent_id

        linked_ids: list[str] | Unset = UNSET
        if not isinstance(self.linked_ids, Unset):
            linked_ids = self.linked_ids

        links: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.links, Unset):
            links = []
            for links_item_data in self.links:
                links_item = links_item_data.to_dict()
                links.append(links_item)

        tags: list[str] | Unset = UNSET
        if not isinstance(self.tags, Unset):
            tags = self.tags

        due_date: None | str | Unset
        if isinstance(self.due_date, Unset):
            due_date = UNSET
        else:
            due_date = self.due_date

        assignee: None | str | Unset
        if isinstance(self.assignee, Unset):
            assignee = UNSET
        else:
            assignee = self.assignee

        assignee_kind: None | str | Unset
        if isinstance(self.assignee_kind, Unset):
            assignee_kind = UNSET
        elif isinstance(self.assignee_kind, ItemPatchAssigneeKindType0):
            assignee_kind = self.assignee_kind.value
        else:
            assignee_kind = self.assignee_kind

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "expected_version": expected_version,
            }
        )
        if title is not UNSET:
            field_dict["title"] = title
        if description is not UNSET:
            field_dict["description"] = description
        if status is not UNSET:
            field_dict["status"] = status
        if waiting_on is not UNSET:
            field_dict["waiting_on"] = waiting_on
        if priority is not UNSET:
            field_dict["priority"] = priority
        if parent_id is not UNSET:
            field_dict["parent_id"] = parent_id
        if linked_ids is not UNSET:
            field_dict["linked_ids"] = linked_ids
        if links is not UNSET:
            field_dict["links"] = links
        if tags is not UNSET:
            field_dict["tags"] = tags
        if due_date is not UNSET:
            field_dict["due_date"] = due_date
        if assignee is not UNSET:
            field_dict["assignee"] = assignee
        if assignee_kind is not UNSET:
            field_dict["assignee_kind"] = assignee_kind

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.item_patch_links_item import ItemPatchLinksItem

        d = dict(src_dict)
        expected_version = d.pop("expected_version")

        title = d.pop("title", UNSET)

        description = d.pop("description", UNSET)

        _status = d.pop("status", UNSET)
        status: ItemPatchStatus | Unset
        if isinstance(_status, Unset):
            status = UNSET
        else:
            status = ItemPatchStatus(_status)

        def _parse_waiting_on(data: object) -> ItemPatchWaitingOnType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                waiting_on_type_0 = ItemPatchWaitingOnType0(data)

                return waiting_on_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(ItemPatchWaitingOnType0 | None | Unset, data)

        waiting_on = _parse_waiting_on(d.pop("waiting_on", UNSET))

        _priority = d.pop("priority", UNSET)
        priority: ItemPatchPriority | Unset
        if isinstance(_priority, Unset):
            priority = UNSET
        else:
            priority = ItemPatchPriority(_priority)

        def _parse_parent_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        parent_id = _parse_parent_id(d.pop("parent_id", UNSET))

        linked_ids = cast(list[str], d.pop("linked_ids", UNSET))

        _links = d.pop("links", UNSET)
        links: list[ItemPatchLinksItem] | Unset = UNSET
        if _links is not UNSET:
            links = []
            for links_item_data in _links:
                links_item = ItemPatchLinksItem.from_dict(links_item_data)

                links.append(links_item)

        tags = cast(list[str], d.pop("tags", UNSET))

        def _parse_due_date(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        due_date = _parse_due_date(d.pop("due_date", UNSET))

        def _parse_assignee(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        assignee = _parse_assignee(d.pop("assignee", UNSET))

        def _parse_assignee_kind(
            data: object,
        ) -> ItemPatchAssigneeKindType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                assignee_kind_type_0 = ItemPatchAssigneeKindType0(data)

                return assignee_kind_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(ItemPatchAssigneeKindType0 | None | Unset, data)

        assignee_kind = _parse_assignee_kind(d.pop("assignee_kind", UNSET))

        item_patch = cls(
            expected_version=expected_version,
            title=title,
            description=description,
            status=status,
            waiting_on=waiting_on,
            priority=priority,
            parent_id=parent_id,
            linked_ids=linked_ids,
            links=links,
            tags=tags,
            due_date=due_date,
            assignee=assignee,
            assignee_kind=assignee_kind,
        )

        return item_patch
