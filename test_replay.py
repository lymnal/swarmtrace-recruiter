import json
import unittest
from copy import deepcopy

from replay import FIXTURE, ROOT, render_page, replay


class PickupReplayTests(unittest.TestCase):
    def setUp(self):
        self.records = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_one_changed_snapshot_changes_one_verdict(self):
        initial = replay(self.records)
        self.assertEqual(initial[-2:], [
            ("Volunteer board", "Correction observed", "E02, E04"),
            ("Print handout", "Stale at last check", "E02, E05"),
        ])
        updated = deepcopy(self.records)
        updated[-1]["after"] = "15:00"
        result = replay(updated)
        self.assertEqual(result[:-1], initial[:-1])
        self.assertEqual(result[-1], ("Print handout", "Correction observed", "E02, E05"))

    def test_static_page_matches_replay(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertEqual(render_page(page, self.records), page)

    def test_chat_does_not_verify_artifact_changes(self):
        initial = replay(self.records)
        self.records[2]["messages"] = [["Board agent", "Everything is fixed."]]
        self.assertEqual(replay(self.records)[3:], initial[3:])
