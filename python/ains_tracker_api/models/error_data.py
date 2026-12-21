from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.error_data_state import ErrorDataState
from ..types import UNSET, Unset

T = TypeVar("T", bound="ErrorData")


@_attrs_define
class ErrorData:
    """What a caller needs to act on. Only these keys are ever present.

    Attributes:
        current_version (int | Unset): On a stale write: the item's version now, a number. Send it as `expected_version`
            once you have looked at what changed.
        holder (str | Unset): Who holds the item.
        session (str | Unset):
        lease_until (str | Unset):
        retry_after (int | str | Unset): Seconds, or a time (RFC 3339).
        state (ErrorDataState | Unset):
        limit (int | Unset):
    """

    current_version: int | Unset = UNSET
    holder: str | Unset = UNSET
    session: str | Unset = UNSET
    lease_until: str | Unset = UNSET
    retry_after: int | str | Unset = UNSET
    state: ErrorDataState | Unset = UNSET
    limit: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        current_version = self.current_version

        holder = self.holder

        session = self.session

        lease_until = self.lease_until

        retry_after: int | str | Unset
        if isinstance(self.retry_after, Unset):
            retry_after = UNSET
        else:
            retry_after = self.retry_after

        state: str | Unset = UNSET
        if not isinstance(self.state, Unset):
            state = self.state.value

        limit = self.limit

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if current_version is not UNSET:
            field_dict["current_version"] = current_version
        if holder is not UNSET:
            field_dict["holder"] = holder
        if session is not UNSET:
            field_dict["session"] = session
        if lease_until is not UNSET:
            field_dict["lease_until"] = lease_until
        if retry_after is not UNSET:
            field_dict["retry_after"] = retry_after
        if state is not UNSET:
            field_dict["state"] = state
        if limit is not UNSET:
            field_dict["limit"] = limit

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        current_version = d.pop("current_version", UNSET)

        holder = d.pop("holder", UNSET)

        session = d.pop("session", UNSET)

        lease_until = d.pop("lease_until", UNSET)

        def _parse_retry_after(data: object) -> int | str | Unset:
            if isinstance(data, Unset):
                return data
            return cast(int | str | Unset, data)

        retry_after = _parse_retry_after(d.pop("retry_after", UNSET))

        _state = d.pop("state", UNSET)
        state: ErrorDataState | Unset
        if isinstance(_state, Unset):
            state = UNSET
        else:
            state = ErrorDataState(_state)

        limit = d.pop("limit", UNSET)

        error_data = cls(
            current_version=current_version,
            holder=holder,
            session=session,
            lease_until=lease_until,
            retry_after=retry_after,
            state=state,
            limit=limit,
        )

        error_data.additional_properties = d
        return error_data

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
