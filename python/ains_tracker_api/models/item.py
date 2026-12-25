from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.item_assignee_kind import ItemAssigneeKind
from ..models.item_priority import ItemPriority
from ..models.item_status import ItemStatus
from ..models.item_updated_by_kind import ItemUpdatedByKind
from ..models.item_waiting_on import ItemWaitingOn
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.assignment import Assignment
    from ..models.handoff import Handoff
    from ..models.item_link import ItemLink


T = TypeVar("T", bound="Item")


@_attrs_define
class Item:
    """
    Attributes:
        id (str): The item's id; the same as `key`, such as `APP-12`.
        key (str):
        project_id (str):
        title (str):
        status (ItemStatus):
        priority (ItemPriority):
        version (int): An opaque number that changes when the item's content does. Send it back as `expected_version`;
            do not add to it.
        description (str | Unset):
        waiting_on (ItemWaitingOn | Unset): Only on a waiting item that says why it waits: for a person (an answer, an
            approval) or for a problem to be fixed. Gone when the item leaves waiting.
        parent_id (str | Unset):
        linked_ids (list[str] | Unset): Items this one depends on.
        links (list[ItemLink] | Unset): External pull requests, docs, or preview links attached to the item.
        tags (list[str] | Unset):
        due_date (datetime.date | Unset):
        assignee (str | Unset):
        assignee_kind (ItemAssigneeKind | Unset):
        request_id (str | Unset):
        created_at (datetime.datetime | Unset):
        updated_at (datetime.datetime | Unset):
        updated_by (str | Unset): Who last changed the item.
        updated_by_kind (ItemUpdatedByKind | Unset): Whether the last change came from an agent or a person.
        assignment (Assignment | Unset):
        handoff (Handoff | Unset):
        needs_repair (bool | Unset): Present and true when the item was edited outside the API: writes are refused (409
            `needs_repair`) until it is repaired.
    """

    id: str
    key: str
    project_id: str
    title: str
    status: ItemStatus
    priority: ItemPriority
    version: int
    description: str | Unset = UNSET
    waiting_on: ItemWaitingOn | Unset = UNSET
    parent_id: str | Unset = UNSET
    linked_ids: list[str] | Unset = UNSET
    links: list[ItemLink] | Unset = UNSET
    tags: list[str] | Unset = UNSET
    due_date: datetime.date | Unset = UNSET
    assignee: str | Unset = UNSET
    assignee_kind: ItemAssigneeKind | Unset = UNSET
    request_id: str | Unset = UNSET
    created_at: datetime.datetime | Unset = UNSET
    updated_at: datetime.datetime | Unset = UNSET
    updated_by: str | Unset = UNSET
    updated_by_kind: ItemUpdatedByKind | Unset = UNSET
    assignment: Assignment | Unset = UNSET
    handoff: Handoff | Unset = UNSET
    needs_repair: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        key = self.key

        project_id = self.project_id

        title = self.title

        status = self.status.value

        priority = self.priority.value

        version = self.version

        description = self.description

        waiting_on: str | Unset = UNSET
        if not isinstance(self.waiting_on, Unset):
            waiting_on = self.waiting_on.value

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

        due_date: str | Unset = UNSET
        if not isinstance(self.due_date, Unset):
            due_date = self.due_date.isoformat()

        assignee = self.assignee

        assignee_kind: str | Unset = UNSET
        if not isinstance(self.assignee_kind, Unset):
            assignee_kind = self.assignee_kind.value

        request_id = self.request_id

        created_at: str | Unset = UNSET
        if not isinstance(self.created_at, Unset):
            created_at = self.created_at.isoformat()

        updated_at: str | Unset = UNSET
        if not isinstance(self.updated_at, Unset):
            updated_at = self.updated_at.isoformat()

        updated_by = self.updated_by

        updated_by_kind: str | Unset = UNSET
        if not isinstance(self.updated_by_kind, Unset):
            updated_by_kind = self.updated_by_kind.value

        assignment: dict[str, Any] | Unset = UNSET
        if not isinstance(self.assignment, Unset):
            assignment = self.assignment.to_dict()

        handoff: dict[str, Any] | Unset = UNSET
        if not isinstance(self.handoff, Unset):
            handoff = self.handoff.to_dict()

        needs_repair = self.needs_repair

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "key": key,
                "project_id": project_id,
                "title": title,
                "status": status,
                "priority": priority,
                "version": version,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description
        if waiting_on is not UNSET:
            field_dict["waiting_on"] = waiting_on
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
        if request_id is not UNSET:
            field_dict["request_id"] = request_id
        if created_at is not UNSET:
            field_dict["created_at"] = created_at
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at
        if updated_by is not UNSET:
            field_dict["updated_by"] = updated_by
        if updated_by_kind is not UNSET:
            field_dict["updated_by_kind"] = updated_by_kind
        if assignment is not UNSET:
            field_dict["assignment"] = assignment
        if handoff is not UNSET:
            field_dict["handoff"] = handoff
        if needs_repair is not UNSET:
            field_dict["needs_repair"] = needs_repair

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.assignment import Assignment
        from ..models.handoff import Handoff
        from ..models.item_link import ItemLink

        d = dict(src_dict)
        id = d.pop("id")

        key = d.pop("key")

        project_id = d.pop("project_id")

        title = d.pop("title")

        status = ItemStatus(d.pop("status"))

        priority = ItemPriority(d.pop("priority"))

        version = d.pop("version")

        description = d.pop("description", UNSET)

        _waiting_on = d.pop("waiting_on", UNSET)
        waiting_on: ItemWaitingOn | Unset
        if isinstance(_waiting_on, Unset):
            waiting_on = UNSET
        else:
            waiting_on = ItemWaitingOn(_waiting_on)

        parent_id = d.pop("parent_id", UNSET)

        linked_ids = cast(list[str], d.pop("linked_ids", UNSET))

        _links = d.pop("links", UNSET)
        links: list[ItemLink] | Unset = UNSET
        if _links is not UNSET:
            links = []
            for links_item_data in _links:
                links_item = ItemLink.from_dict(links_item_data)

                links.append(links_item)

        tags = cast(list[str], d.pop("tags", UNSET))

        _due_date = d.pop("due_date", UNSET)
        due_date: datetime.date | Unset
        if isinstance(_due_date, Unset):
            due_date = UNSET
        else:
            due_date = datetime.date.fromisoformat(_due_date)

        assignee = d.pop("assignee", UNSET)

        _assignee_kind = d.pop("assignee_kind", UNSET)
        assignee_kind: ItemAssigneeKind | Unset
        if isinstance(_assignee_kind, Unset):
            assignee_kind = UNSET
        else:
            assignee_kind = ItemAssigneeKind(_assignee_kind)

        request_id = d.pop("request_id", UNSET)

        _created_at = d.pop("created_at", UNSET)
        created_at: datetime.datetime | Unset
        if isinstance(_created_at, Unset):
            created_at = UNSET
        else:
            created_at = datetime.datetime.fromisoformat(_created_at)

        _updated_at = d.pop("updated_at", UNSET)
        updated_at: datetime.datetime | Unset
        if isinstance(_updated_at, Unset):
            updated_at = UNSET
        else:
            updated_at = datetime.datetime.fromisoformat(_updated_at)

        updated_by = d.pop("updated_by", UNSET)

        _updated_by_kind = d.pop("updated_by_kind", UNSET)
        updated_by_kind: ItemUpdatedByKind | Unset
        if isinstance(_updated_by_kind, Unset):
            updated_by_kind = UNSET
        else:
            updated_by_kind = ItemUpdatedByKind(_updated_by_kind)

        _assignment = d.pop("assignment", UNSET)
        assignment: Assignment | Unset
        if isinstance(_assignment, Unset):
            assignment = UNSET
        else:
            assignment = Assignment.from_dict(_assignment)

        _handoff = d.pop("handoff", UNSET)
        handoff: Handoff | Unset
        if isinstance(_handoff, Unset):
            handoff = UNSET
        else:
            handoff = Handoff.from_dict(_handoff)

        needs_repair = d.pop("needs_repair", UNSET)

        item = cls(
            id=id,
            key=key,
            project_id=project_id,
            title=title,
            status=status,
            priority=priority,
            version=version,
            description=description,
            waiting_on=waiting_on,
            parent_id=parent_id,
            linked_ids=linked_ids,
            links=links,
            tags=tags,
            due_date=due_date,
            assignee=assignee,
            assignee_kind=assignee_kind,
            request_id=request_id,
            created_at=created_at,
            updated_at=updated_at,
            updated_by=updated_by,
            updated_by_kind=updated_by_kind,
            assignment=assignment,
            handoff=handoff,
            needs_repair=needs_repair,
        )

        item.additional_properties = d
        return item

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
