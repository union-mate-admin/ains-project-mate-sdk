from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="NewEmbedSession")


@_attrs_define
class NewEmbedSession:
    """
    Attributes:
        parent_origin (str): The origin of the page that holds the frame; it must equal the token's.
    """

    parent_origin: str

    def to_dict(self) -> dict[str, Any]:
        parent_origin = self.parent_origin

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "parent_origin": parent_origin,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        parent_origin = d.pop("parent_origin")

        new_embed_session = cls(
            parent_origin=parent_origin,
        )

        return new_embed_session
