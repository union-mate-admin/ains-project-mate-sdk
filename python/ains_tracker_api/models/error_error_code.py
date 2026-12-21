from enum import StrEnum


class ErrorErrorCode(StrEnum):
    BALANCE_EMPTY = "balance_empty"
    CONFLICT = "conflict"
    FORBIDDEN = "forbidden"
    INTERNAL = "internal"
    INVALID_KEY = "invalid_key"
    INVALID_REQUEST = "invalid_request"
    NOT_FOUND = "not_found"
    PRECONDITION_FAILED = "precondition_failed"
    RATE_LIMITED = "rate_limited"
    TEMPORARILY_UNAVAILABLE = "temporarily_unavailable"
    TOO_LARGE = "too_large"
    VERSION_CONFLICT = "version_conflict"

    def __str__(self) -> str:
        return str(self.value)
