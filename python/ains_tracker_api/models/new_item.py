from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..models.new_item_assignee_kind import NewItemAssigneeKind
from ..models.new_item_priority import NewItemPriority
from ..models.new_item_status import NewItemStatus
from ..models.new_item_waiting_on import NewItemWaitingOn
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.new_item_links_item import NewItemLinksItem


T = TypeVar("T", bound="NewItem")


@_attrs_define
class NewItem:
    """
    Attributes:
        title (str):
        project_id (str | Unset):
        description (str | Unset):
        status (NewItemStatus | Unset):
        waiting_on (NewItemWaitingOn | Unset): Only with status waiting.
        priority (NewItemPriority | Unset):
        parent_id (str | Unset):
        assignee (str | Unset):
        assignee_kind (NewItemAssigneeKind | Unset):
        tags (list[str] | Unset):
        linked_ids (list[str] | Unset):
        links (list[NewItemLinksItem] | Unset):
        due_date (str | Unset):
        request_id (str | Unset):
    """

    title: str
    project_id: str | Unset = UNSET
    description: str | Unset = UNSET
    status: NewItemStatus | Unset = UNSET
    waiting_on: NewItemWaitingOn | Unset = UNSET
    priority: NewItemPriority | Unset = UNSET
    parent_id: str | Unset = UNSET
    assignee: str | Unset = UNSET
    assignee_kind: NewItemAssigneeKind | Unset = UNSET
    tags: list[str] | Unset = UNSET
    linked_ids: list[str] | Unset = UNSET
    links: list[NewItemLinksItem] | Unset = UNSET
    due_date: str | Unset = UNSET
    request_id: str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        title = self.title

        project_id = self.project_id

        description = self.description

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value

        waiting_on: str | Unset = UNSET
        if not isinstance(self.waiting_on, Unset):
            waiting_on = self.waiting_on.value

        priority: str | Unset = UNSET
        if not isinstance(self.priority, Unset):
            priority = self.priority.value

        parent_id = self.parent_id

        assignee = self.assignee

        assignee_kind: str | Unset = UNSET
        if not isinstance(self.assignee_kind, Unset):
            assignee_kind = self.assignee_kind.value

        tags: list[str] | Unset = UNSET
        if not isinstance(self.tags, Unset):
            tags = self.tags

        linked_ids: list[str] | Unset = UNSET
        if not isinstance(self.linked_ids, Unset):
            linked_ids = self.linked_ids

        links: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.links, Unset):
            links = []
            for links_item_data in self.links:
                links_item = links_item_data.to_dict()
                links.append(links_item)

        due_date = self.due_date

        request_id = self.request_id

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "title": title,
            }
        )
        if project_id is not UNSET:
            field_dict["project_id"] = project_id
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
        if assignee is not UNSET:
            field_dict["assignee"] = assignee
        if assignee_kind is not UNSET:
            field_dict["assignee_kind"] = assignee_kind
        if tags is not UNSET:
            field_dict["tags"] = tags
        if linked_ids is not UNSET:
            field_dict["linked_ids"] = linked_ids
        if links is not UNSET:
            field_dict["links"] = links
        if due_date is not UNSET:
            field_dict["due_date"] = due_date
        if request_id is not UNSET:
            field_dict["request_id"] = request_id

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.new_item_links_item import NewItemLinksItem

        d = dict(src_dict)
        title = d.pop("title")

        project_id = d.pop("project_id", UNSET)

        description = d.pop("description", UNSET)

        _status = d.pop("status", UNSET)
        status: NewItemStatus | Unset
        if isinstance(_status, Unset):
            status = UNSET
        else:
            status = NewItemStatus(_status)

        _waiting_on = d.pop("waiting_on", UNSET)
        waiting_on: NewItemWaitingOn | Unset
        if isinstance(_waiting_on, Unset):
            waiting_on = UNSET
        else:
            waiting_on = NewItemWaitingOn(_waiting_on)

        _priority = d.pop("priority", UNSET)
        priority: NewItemPriority | Unset
        if isinstance(_priority, Unset):
            priority = UNSET
        else:
            priority = NewItemPriority(_priority)

        parent_id = d.pop("parent_id", UNSET)

        assignee = d.pop("assignee", UNSET)

        _assignee_kind = d.pop("assignee_kind", UNSET)
        assignee_kind: NewItemAssigneeKind | Unset
        if isinstance(_assignee_kind, Unset):
            assignee_kind = UNSET
        else:
            assignee_kind = NewItemAssigneeKind(_assignee_kind)

        tags = cast(list[str], d.pop("tags", UNSET))

        linked_ids = cast(list[str], d.pop("linked_ids", UNSET))

        _links = d.pop("links", UNSET)
        links: list[NewItemLinksItem] | Unset = UNSET
        if _links is not UNSET:
            links = []
            for links_item_data in _links:
                links_item = NewItemLinksItem.from_dict(links_item_data)

                links.append(links_item)

        due_date = d.pop("due_date", UNSET)

        request_id = d.pop("request_id", UNSET)

        new_item = cls(
            title=title,
            project_id=project_id,
            description=description,
            status=status,
            waiting_on=waiting_on,
            priority=priority,
            parent_id=parent_id,
            assignee=assignee,
            assignee_kind=assignee_kind,
            tags=tags,
            linked_ids=linked_ids,
            links=links,
            due_date=due_date,
            request_id=request_id,
        )

        return new_item
