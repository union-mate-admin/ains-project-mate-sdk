from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.comment_author_kind import CommentAuthorKind
from ..types import UNSET, Unset

T = TypeVar("T", bound="Comment")


@_attrs_define
class Comment:
    """
    Attributes:
        id (str):
        item_id (str):
        author (str):
        author_kind (CommentAuthorKind):
        text (str):
        created_at (datetime.datetime):
        session (str | Unset):
    """

    id: str
    item_id: str
    author: str
    author_kind: CommentAuthorKind
    text: str
    created_at: datetime.datetime
    session: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        item_id = self.item_id

        author = self.author

        author_kind = self.author_kind.value

        text = self.text

        created_at = self.created_at.isoformat()

        session = self.session

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "item_id": item_id,
                "author": author,
                "author_kind": author_kind,
                "text": text,
                "created_at": created_at,
            }
        )
        if session is not UNSET:
            field_dict["session"] = session

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        id = d.pop("id")

        item_id = d.pop("item_id")

        author = d.pop("author")

        author_kind = CommentAuthorKind(d.pop("author_kind"))

        text = d.pop("text")

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        session = d.pop("session", UNSET)

        comment = cls(
            id=id,
            item_id=item_id,
            author=author,
            author_kind=author_kind,
            text=text,
            created_at=created_at,
            session=session,
        )

        comment.additional_properties = d
        return comment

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
