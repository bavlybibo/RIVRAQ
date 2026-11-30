"""Synthetic reviewer UI fixtures; NEVER external human review evidence."""

from __future__ import annotations

from copy import deepcopy
import unittest

from rivraq.review_workbook import QUESTIONS, render_review_workbook
from rivraq.science import EvidenceError


EVENT = "us99999review"
HASH = "a" * 64
POINTER = "/properties/products/origin/0"
GRADE = "USER_SUPPLIED_UNVERIFIED_FRAME"


def source_only_fixture():
    version = {"update_millis": 1000, "status": "UPDATE",
               "source_json_pointer": POINTER,
               "reported_properties": {"latitude": "13.4", "magnitude": "5.1",
                                       "magnitude-type": "mb"}}
    event = {"event_id": EVENT, "raw_file": "synthetic-review.geojson",
             "raw_sha256": HASH, "source_url": "https://earthquake.usgs.gov/fdsnws/event/1/query?test=review",
             "parsed": {"chains": [{"source": "us", "type": "origin", "code": EVENT,
                                    "versions": [version]}]}}
    rows = [{"case_id": f"case-{index:02d}", "event_id": EVENT, "source": "us",
             "product_type": "origin", "code": EVENT, "update_millis": 1000,
             "claim_id": name, "source_json_pointer": POINTER,
             "earlier_json_pointer": "", "source_sha256": HASH}
            for index, name in enumerate(QUESTIONS)]
    return rows, [event]


class OfflineHumanWorkbookTests(unittest.TestCase):
    def test_readonly_single_version_is_explicitly_first_included_not_fabricated_prior(self):
        rows, events = source_only_fixture()
        payload = render_review_workbook(rows, events, selection_sha256="b" * 64, frame_grade=GRADE)
        self.assertEqual(payload, render_review_workbook(rows, events, selection_sha256="b" * 64,
                                                         frame_grade=GRADE))
        self.assertEqual(len(payload), len(payload.decode("utf-8").encode("utf-8")))
        self.assertEqual(payload.count(b"Case ID:"), 8)
        self.assertIn(b"First included versions: 1", payload)
        self.assertIn(b"PRACTICE ONLY", payload)
        self.assertIn(b"no earlier included product", payload)
        self.assertIn(b"13.4", payload)
        self.assertIn(b"/properties/products/origin/0", payload)
        self.assertIn(HASH.encode(), payload)
        self.assertIn(b'caption>', payload)
        self.assertIn(b'scope="row"', payload)
        self.assertIn(b'tabindex="0"', payload)
        self.assertIn(b"default-src 'none'", payload)
        self.assertNotIn(b'<script', payload.lower())
        self.assertNotIn(b'predicted_verdict', payload)
        self.assertNotIn(b'SUPPORTED', payload)

    def test_raw_scientific_values_and_case_ids_cannot_inject_markup(self):
        rows, events = source_only_fixture()
        props = events[0]["parsed"]["chains"][0]["versions"][0]["reported_properties"]
        props["malicious"] = '<img src=x onerror="alert(1)">'
        rows[0]["case_id"] = '<script>alert(1)</script>'
        payload = render_review_workbook(rows, events, selection_sha256="b" * 64, frame_grade=GRADE)
        self.assertIn(b'&lt;img src=x onerror=&quot;alert(1)&quot;&gt;', payload)
        self.assertIn(b'&lt;script&gt;alert(1)&lt;/script&gt;', payload)
        self.assertNotIn(b'<img', payload)
        self.assertNotIn(b'<script', payload)

    def test_unknown_or_forged_version_pointer_is_not_displayed(self):
        rows, events = source_only_fixture()
        poisoned = deepcopy(rows)
        poisoned[0]["source_json_pointer"] = "/properties/products/origin/999"
        with self.assertRaisesRegex(EvidenceError, "pointer"):
            render_review_workbook(poisoned, events, selection_sha256="b" * 64, frame_grade=GRADE)
        poisoned = deepcopy(rows)
        poisoned[0]["event_id"] = "uncaptured"
        with self.assertRaisesRegex(EvidenceError, "inventory disagrees|uncaptured"):
            render_review_workbook(poisoned, events, selection_sha256="b" * 64, frame_grade=GRADE)
        poisoned = deepcopy(rows)
        poisoned[1]["update_millis"] = 1001
        with self.assertRaisesRegex(EvidenceError, "same selected product"):
            render_review_workbook(poisoned, events, selection_sha256="b" * 64, frame_grade=GRADE)
        unsafe_events = deepcopy(events)
        unsafe_events[0]["source_url"] = "javascript:alert(1)"
        with self.assertRaisesRegex(EvidenceError, "canonical official source"):
            render_review_workbook(rows, unsafe_events, selection_sha256="b" * 64, frame_grade=GRADE)


if __name__ == "__main__":
    unittest.main()
