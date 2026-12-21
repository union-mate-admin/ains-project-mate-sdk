"""Run: AINS_API_KEY=ainsb_test_... python3 examples/quickstart.py"""

import os

from ains_project_mate import DEFAULT_BASE_URL, ProjectMate, VersionConflictError

with ProjectMate(
    api_key=os.environ["AINS_API_KEY"],
    base_url=os.environ.get("AINS_BASE_URL", DEFAULT_BASE_URL),
    workspace="quickstart",
    actor="agent-1",
    actor_kind="agent",
    session="run-1",
) as pm:
    project = pm.create_project("APP", "Launch")["project"]
    item = pm.create_item("Write onboarding guide", project_id=project["key"], priority="high")["item"]
    print("Created:", item["id"], f"v{item['version']}")

    taken = pm.assign_next(filter={"project_id": "APP"})
    if taken:
        pm.add_comment(taken["item"]["id"], "Draft complete.")
        try:
            done = pm.update_item(taken["item"]["id"], expected_version=taken["item"]["version"], status="done")["item"]
            print("Done:", done["id"], "updated_by:", done.get("updated_by"))
        except VersionConflictError as err:
            print("Conflict; current version:", err.current_version)
            raise

    poll1 = pm.list_items(project_id="APP")
    poll2 = pm.list_items(project_id="APP", if_none_match=poll1["etag"])
    print("Unchanged poll modified?", poll2["modified"])

    pm.delete_workspace()
