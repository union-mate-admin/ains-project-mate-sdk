from enum import StrEnum


class WebhookPatchEventsItem(StrEnum):
    COMMENT_CREATED = "comment.created"
    ITEM_ASSIGNED = "item.assigned"
    ITEM_CHANGED = "item.changed"
    ITEM_CREATED = "item.created"
    ITEM_RELEASED = "item.released"
    ITEM_REMOVED = "item.removed"
    ITEM_STALE = "item.stale"
    ITEM_STATUS_CHANGED = "item.status_changed"

    def __str__(self) -> str:
        return str(self.value)
