from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

from ..models.session_end_mode import SessionEndMode
from ..models.session_end_state import SessionEndState
from ..types import UNSET, Unset

T = TypeVar("T", bound="SessionEnd")


@_attrs_define
class SessionEnd:
    """
    Attributes:
        mode (SessionEndMode | Unset):
        state (SessionEndState | Unset):
    """

    mode: SessionEndMode | Unset = UNSET
    state: SessionEndState | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        mode: str | Unset = UNSET
        if not isinstance(self.mode, Unset):
            mode = self.mode.value

        state: str | Unset = UNSET
        if not isinstance(self.state, Unset):
            state = self.state.value

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if mode is not UNSET:
            field_dict["mode"] = mode
        if state is not UNSET:
            field_dict["state"] = state

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        _mode = d.pop("mode", UNSET)
        mode: SessionEndMode | Unset
        if isinstance(_mode, Unset):
            mode = UNSET
        else:
            mode = SessionEndMode(_mode)

        _state = d.pop("state", UNSET)
        state: SessionEndState | Unset
        if isinstance(_state, Unset):
            state = UNSET
        else:
            state = SessionEndState(_state)

        session_end = cls(
            mode=mode,
            state=state,
        )

        return session_end
