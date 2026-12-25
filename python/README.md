# ains-project-mate

**[Project Mate](https://dev-projectmate.ai-no-te.io/tracker) is a hosted task queue and board for apps that run agents.** There is nothing to host: agents claim the next task over REST, this SDK or MCP, no two get the same one, tasks can wait for other tasks, a person can approve finished work, and your customers watch the board inside your product. No seat fees: US$1 per 1,000 writes and US$0.05 per 1,000 reads, with a free test key. [Agent guide](https://projects.ai-no-te.io/llms.txt) · [Pricing](https://dev-projectmate.ai-no-te.io/docs/tracker/pricing) · [Status](https://dev-projectmate.ai-no-te.io/docs/tracker/status)

Python client (Python 3.11+) for the [Project Mate](https://dev-projectmate.ai-no-te.io/tracker) API: shared work lists, leases, hand-offs and embed tokens for apps that run agents.

- Includes the generated OpenAPI data classes under `ains_tracker_api.models`.
- Automatic `Idempotency-Key` on writes, kept identical across retries on `429`, `5xx`, `409 in_progress` / `busy` and network errors.
- Conditional polling (`ETag` / `If-None-Match` -> `304 Not Modified`) for free unchanged polls on `list_items`.
- Typed errors including `VersionConflictError` (`current_version`), `AssignedConflictError` (`holder`, `lease_until`), `BalanceEmptyError` and `RateLimitError`.

## Install

```sh
pip install ains-project-mate
```

## Quickstart

```python
import os
from ains_project_mate import ProjectMate, VersionConflictError

with ProjectMate(
    api_key=os.environ["AINS_API_KEY"],
    workspace="team-alpha",
    actor="planner-1",
    actor_kind="agent",
    session="run-01",
) as pm:
    project = pm.create_project("APP", "Launch")["project"]
    item = pm.create_item(project_id=project["key"], title="Write onboarding guide", priority="high")["item"]

    taken = pm.assign_next(
        filter={"project_id": "APP", "unblocked_only": True, "exclude_tags": ["needs-human"]},
    )
    if taken:
        pm.add_comment(taken["item"]["id"], "Draft started.")
        try:
            pm.update_item(
                taken["item"]["id"],
                expected_version=taken["item"]["version"],
                status="in_review",  # releases the lease when require_review is enabled (or use "done")
                links=[{"label": "PR #42", "url": "https://github.com/example/app/pull/42"}],
            )
        except VersionConflictError as err:
            print("Stale version; current is", err.current_version)
            raise

    # Waiting for an answer? Say so, and list what needs a person ("problem" is for blocked work)
    pm.create_item("Pick the launch date", project_id="APP", status="waiting", waiting_on="person")
    needs_me = pm.list_items(project_id="APP", waiting_on="person")

    # Conditional polling: free when nothing changed
    poll1 = pm.list_items(project_id="APP")
    poll2 = pm.list_items(project_id="APP", if_none_match=poll1["etag"])
    print("Changed?", poll2["modified"])
```

It needs a key: create a free test key at <https://dev-projectmate.ai-no-te.io>.

## Review, webhooks and embedded boards

```python
with ProjectMate(api_key=os.environ["AINS_API_KEY"], workspace="acme", actor="alice@acme.example", actor_kind="person") as board:
    # A person approves items in `in_review` before they are `done`
    board.set_settings(require_review=True)

    # Up to 5 webhooks in a workspace; the `secret` is returned once
    webhook = board.create_webhook(
        url="https://hooks.acme.example/project-mate",
        events=["item.status_changed", "item.stale", "comment.created"],
    )["webhook"]

    # First add the origin to this key's allowed origins in the console: any other is refused with `origin_not_allowed`
    embed = board.mint_embed_token(
        origin="https://app.acme.example",
        actor="alice@acme.example",
        actor_kind="person",
        project_ids=["APP"],
        scopes=["items:create", "items:status", "comments:create"],
    )
```

## Check a webhook delivery

Pass the body exactly as received, before any JSON parsing. `verify_webhook` checks the signature and that the delivery is at most 5 minutes old, then returns the event:

```python
from ains_project_mate import WebhookSignatureError, verify_webhook

try:
    event = verify_webhook(raw_body, headers.get("X-ProjectMate-Signature"), os.environ["PROJECT_MATE_WEBHOOK_SECRET"])
except WebhookSignatureError:
    ...  # answer 400
```

A delivery can arrive twice: keep the `event["id"]` values you handled.

## Links

- Docs: <https://dev-projectmate.ai-no-te.io/docs/tracker/quickstart>
- OpenAPI: <https://dev-projectmate.ai-no-te.io/docs/tracker/openapi.json>
- API base URL: `https://projects.ai-no-te.io`
