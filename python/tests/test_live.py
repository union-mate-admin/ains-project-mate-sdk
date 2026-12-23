"""Against the real API, with agents competing for the same items. Needs a test key (free, a sandbox cleared after 24 h):

    AINS_API_KEY=ainsb_test_... python -m unittest tests.test_live

Without a key it is skipped. It refuses a live key: it must never write to a customer's boards or cost anything.
"""

import os
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

from ains_project_mate import ProjectMate, VersionConflictError

KEY = os.environ.get("AINS_API_KEY", "")
# A test key may make 20 calls a minute, so the run is sized to end within about two of those minutes: the calls that wait
# are the limit at work, not a fault.
AGENTS, FIRST = 6, 6


@unittest.skipUnless(KEY, "no AINS_API_KEY")
class LiveTest(unittest.TestCase):
    def test_competing_agents_never_hold_the_same_item(self) -> None:
        self.assertTrue(KEY.startswith("ainsb_test_"), "this test only runs with a test key (ainsb_test_...)")
        run = f"live-py-{int(time.time() * 1000):x}"
        extra = {"base_url": os.environ["AINS_BASE_URL"]} if os.environ.get("AINS_BASE_URL") else {}

        def client(actor: str) -> ProjectMate:
            return ProjectMate(KEY, workspace=run, actor=actor, actor_kind="agent", session=f"{run}-{actor}", max_retries=5, **extra)

        with client("setup") as setup:
            try:
                setup.create_project("LIVE", "Live test")
                first = [setup.create_item(project_id="LIVE", title=f"Step {i}")["item"]["id"] for i in range(FIRST)]
                last = setup.create_item(project_id="LIVE", title="Finish", priority="urgent", linked_ids=first)["item"]["id"]
                taken: list[tuple[str, str]] = []
                done: set[str] = set()
                deadline = time.monotonic() + 170

                def work(n: int) -> None:
                    with client(f"worker-{n}") as me:
                        while len(done) <= FIRST and time.monotonic() < deadline:
                            got = me.assign_next(filter={"project_id": "LIVE", "unblocked_only": True})
                            if not got:
                                time.sleep(5)
                                continue
                            item = got["item"]
                            taken.append((item["id"], f"worker-{n}"))
                            if item["id"] == last and not done.issuperset(first):
                                raise AssertionError("the last item was given out before what it waits for")
                            me.update_item(item["id"], expected_version=item["version"], status="done")
                            done.add(item["id"])

                with ThreadPoolExecutor(AGENTS) as pool:
                    for f in [pool.submit(work, n) for n in range(AGENTS)]:
                        f.result()
                self.assertEqual(sorted(i for i, _ in taken), sorted([*first, last]), "each item given out exactly once")
                self.assertGreater(len({w for _, w in taken}), 1, "more than one agent got work")

                item = setup.create_item(project_id="LIVE", title="Contested")["item"]
                setup.update_item(item["id"], expected_version=item["version"], title="first")
                with self.assertRaises(VersionConflictError):
                    setup.update_item(item["id"], expected_version=item["version"], title="second")
            finally:
                setup.delete_workspace()
