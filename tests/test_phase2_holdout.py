"""All Phase 2 acquisition/reviewer fixtures here are explicitly SYNTHETIC.

They test the machinery; they are NOT new independent USGS captures or real
human expert labels and must never enter an externally reported denominator.
"""

from __future__ import annotations

import csv
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from urllib.error import URLError
from urllib.parse import parse_qs, urlparse

from rivraq.claim_passport import make_passport
from rivraq.human_validation import CLAIM_IDS, development_event_ids, evaluate_external_labels
from rivraq.phase2_holdout import (ANNOTATION_PROTOCOL_ID, FRAME_MAX_BYTES, REVIEW_CLAIMS, _packet_rows, audit_captures,
                                   PROSPECTIVE_SEED, PROSPECTIVE_TARGET,
                                   capture_selected, download_frame,
                                   evaluate_blind_review, frame_url, freeze_selection,
                                   load_selection, make_selection, prepare_blind_review)
from rivraq.research_capture import capture_event
from rivraq.review_workbook import QUESTIONS, render_review_workbook
from rivraq.science import EvidenceError


START, END = "2026-12-05", "2026-12-11"
SOURCE_URL = frame_url(START, END)
DAY = int(datetime(2026, 12, 6, tzinfo=timezone.utc).timestamp() * 1000)
NEW_IDS = ("us99999f01", "us99999f02", "us99999f03", "us99999f04", "us99999f05")
REAL = (Path(__file__).resolve().parents[1] / "data" /
        "comcat_us6000ue3p_superseded_2026-11-29.geojson").read_bytes()


def synthetic_feed(*, ids=NEW_IDS) -> bytes:
    features = []
    for n, eid in enumerate(ids):
        features.append({"type": "Feature", "id": eid,
                         "properties": {"mag": [4.6, 5.7, 6.7][n % 3], "time": DAY + n * 1000},
                         "geometry": {"type": "Point", "coordinates":
                                      [-120.0 if n % 2 else 44.0, 33.0, 5.0]}})
    return json.dumps({"type": "FeatureCollection", "features": features}).encode()


def synthetic_event(eid: str) -> bytes:
    original = json.loads(REAL)
    original["id"] = eid
    return json.dumps(original, ensure_ascii=False).encode()


class FakeReply:
    status = 200
    headers = {"Content-Type": "application/json", "Date": "Sun, 06 Dec 2026 12:00:00 GMT"}

    def __init__(self, data: bytes, url: str):
        self.data, self.url = data, url

    def geturl(self):
        return self.url

    def read(self, _max_bytes):
        return self.data

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


class ProspectiveHoldoutPipelineTests(unittest.TestCase):
    def test_label_schema_covers_exactly_the_claims_in_blind_packet(self):
        self.assertEqual(CLAIM_IDS, frozenset(REVIEW_CLAIMS))
        self.assertEqual(set(QUESTIONS), CLAIM_IDS)

    def make_frozen(self, root: Path, *, ids=NEW_IDS, target=4,
                    synthetic_transport_receipt=False) -> dict:
        if synthetic_transport_receipt:
            # Four available SYNTHETIC events under the actual up-to-24 policy.
            ids, target = ids[:4], PROSPECTIVE_TARGET
        frame = synthetic_feed(ids=ids)
        # The following receipt is MOCKED only inside a SYNTHETIC unit test.
        # It is not an actual independent USGS acquisition or a real benchmark.
        mocked_receipt = ({"url": SOURCE_URL, "status": 200,
                           "headers_recorded": {"Content-Type": "application/json"},
                           "local_captured_at": "2026-12-11T00:05:00Z",
                           "sha256": hashlib.sha256(frame).hexdigest(), "bytes": len(frame),
                           "http_method": "GET", "redirect_followed": False,
                           "publisher_signature_verified": False}
                          if synthetic_transport_receipt else None)
        selection = make_selection(frame, start=START, end=END,
                                   seed=PROSPECTIVE_SEED if synthetic_transport_receipt else "PUBLIC-PREREG-DEC-2026", max_events=target,
                                   source_url=SOURCE_URL, source_receipt=mocked_receipt)
        freeze_selection(root, frame, selection)
        return selection

    def test_all_development_exposed_events_are_excluded_not_just_three_histories(self):
        exposed = development_event_ids()
        self.assertGreaterEqual(len(exposed), 80)
        proposal = json.loads((Path(__file__).resolve().parents[1] / "data" /
                               "phase2_preregistration_v0.17.json").read_bytes())
        self.assertEqual(proposal["known_development_event_ids_count"], len(exposed))
        self.assertEqual(proposal["known_development_event_ids_sha256"], hashlib.sha256(
            (json.dumps({"ids": sorted(exposed)}, sort_keys=True, ensure_ascii=False,
                        separators=(",", ":")) + "\n").encode()).hexdigest())
        self.assertEqual(frame_url(proposal["frame_utc_start_inclusive"],
                                   proposal["frame_utc_end_exclusive"]).split("&minmagnitude=")[1],
                         "4.5&orderby=time&limit=2000")
        self.assertIn("us6000ue97", exposed)
        self.assertIn("us6000ue3p", exposed)
        original_feed = json.loads((Path(__file__).resolve().parents[1] / "data" /
                                    "usgs_4p5_week_capture_2026-11-29.json").read_bytes())
        feed_event = original_feed["features"][0]["id"]
        self.assertIn(feed_event, exposed)
        new = make_selection(synthetic_feed(ids=(feed_event, *NEW_IDS)),
                             start=START, end=END, seed="sealed", max_events=4,
                             source_url=SOURCE_URL)
        self.assertEqual(new["sample"]["skip_reasons"]["exposed_in_development"], 1)
        self.assertNotIn(feed_event, {item["event_id"] for item in new["selected"]})
        label = {"case_id": "x", "event_id": feed_event, "source": "us", "product_type": "origin",
                 "code": "x", "update_millis": 100, "claim_id": "origin_estimate_revision",
                 "reviewer_a": "a", "reviewer_b": "b", "reviewer_a_verdict": "WITHHELD",
                 "reviewer_b_verdict": "WITHHELD", "adjudicated_verdict": "WITHHELD",
                 "annotation_protocol_id": "protocol"}
        with self.assertRaisesRegex(EvidenceError, "development event"):
            evaluate_external_labels([label], lambda row: "WITHHELD")

    def test_selection_is_seeded_deterministic_bounded_and_no_clipping(self):
        raw = synthetic_feed(ids=NEW_IDS)
        one = make_selection(raw, start=START, end=END, seed="seed", max_events=4,
                             source_url=SOURCE_URL)
        two = make_selection(raw, start=START, end=END, seed="seed", max_events=4,
                             source_url=SOURCE_URL)
        self.assertEqual(one, two)
        self.assertEqual(one["sample"]["eligible_event_clusters"], 5)
        self.assertEqual(sum(one["sample"]["eligible_by_stratum"].values()), 5)
        self.assertEqual(sum(one["sample"]["selected_by_stratum"].values()), 4)
        self.assertEqual(one["sample"]["selected_event_clusters"], 4)
        self.assertEqual(len(set(x["event_id"] for x in one["selected"])), 4)
        self.assertEqual(one["status"], "SELECTED_NOT_CAPTURED_NOT_HUMAN_REVIEWED")
        with self.assertRaisesRegex(EvidenceError, "duplicate event IDs"):
            make_selection(synthetic_feed(ids=(NEW_IDS[0], NEW_IDS[0])), start=START, end=END,
                           seed="seed", max_events=4, source_url=SOURCE_URL)
        with self.assertRaisesRegex(EvidenceError, "No eligible"):
            make_selection(synthetic_feed(ids=("us6000ue3p",)), start=START, end=END,
                           seed="seed", max_events=4, source_url=SOURCE_URL)
        with self.assertRaisesRegex(EvidenceError, "2,000-row cap"):
            make_selection(synthetic_feed(ids=tuple(f"us{i:08d}" for i in range(2000))),
                           start=START, end=END, seed="seed", max_events=4, source_url=SOURCE_URL)
        self.assertNotIn("includesuperseded", SOURCE_URL)

    def test_api_frame_scope_and_failure_do_not_invent_responses(self):
        raw = synthetic_feed()
        body, receipt = download_frame(START, END,
                                       opener=lambda req, timeout: FakeReply(raw, req.full_url))
        self.assertEqual(body, raw)
        self.assertEqual(receipt["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertFalse(receipt["publisher_signature_verified"])
        self.assertEqual(receipt["url"], SOURCE_URL)
        self.assertEqual(receipt["http_method"], "GET")
        self.assertIs(receipt["redirect_followed"], False)
        with self.assertRaisesRegex(EvidenceError, "no fabricated"):
            download_frame(START, END, opener=lambda *_a, **_kw: (_ for _ in ()).throw(URLError("offline")))
        with self.assertRaisesRegex(EvidenceError, "redirected"):
            download_frame(START, END,
                           opener=lambda *_a, **_kw: FakeReply(raw, "https://fake.invalid"))
        with self.assertRaisesRegex(EvidenceError, "oversized"):
            make_selection(b"x" * (FRAME_MAX_BYTES + 1), start=START, end=END,
                           seed="seed", max_events=4, source_url=SOURCE_URL)

    def test_freeze_replay_detects_manifest_and_original_frame_mutations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "phase2"
            selected = self.make_frozen(root)
            self.assertEqual(load_selection(root), selected)
            with self.assertRaisesRegex(EvidenceError, "already contains"):
                freeze_selection(root, synthetic_feed(), selected)
            (root / "sampling-frame-original.geojson").write_bytes(b"modified")
            with self.assertRaises(EvidenceError):
                load_selection(root)

    def test_unverified_frame_receipt_does_not_impersonate_official_headers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "phase2"
            self.make_frozen(root)
            self.assertFalse(load_selection(root)["frame"]["source_receipt"]["http_headers_preserved"])
            self.assertEqual(load_selection(root)["frame"]["source_acquisition_grade"],
                             "USER_SUPPLIED_UNVERIFIED_FRAME")
            with self.assertRaisesRegex(EvidenceError, "Unverified sampling frame"):
                evaluate_blind_review(root)

    def test_partial_time_window_cannot_be_certified_as_prospective_frame(self):
        raw = synthetic_feed()
        receipt = {"url": SOURCE_URL, "status": 200,
                   "headers_recorded": {"Content-Type": "application/json"},
                   "local_captured_at": "2026-12-10T23:59:59Z",
                   "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
                   "http_method": "GET", "redirect_followed": False,
                   "publisher_signature_verified": False}
        with self.assertRaisesRegex(EvidenceError, "before the UTC sampling window ended"):
            make_selection(raw, start=START, end=END, seed="fixed", max_events=4,
                           source_url=SOURCE_URL, source_receipt=receipt)
        receipt["local_captured_at"] = "2026-12-11T00:00:00Z"
        accepted = make_selection(raw, start=START, end=END, seed="fixed", max_events=4,
                                  source_url=SOURCE_URL, source_receipt=receipt)
        self.assertEqual(accepted["frame"]["source_acquisition_grade"],
                         "RECORDED_OFFICIAL_HTTPS_HTTP_200_LOCALLY_UNATTESTED")

    def test_incomplete_captures_block_blind_packet_and_do_not_replace_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "phase2"
            selected = self.make_frozen(root)
            unavailable = lambda *_a, **_kw: (_ for _ in ()).throw(URLError("offline"))
            failures = capture_selected(root, opener=unavailable, delay_seconds=0)
            self.assertEqual(failures["completion"], "INCOMPLETE")
            self.assertEqual(len(failures["failures"]), 4)
            self.assertEqual([x["event_id"] for x in failures["failures"]],
                             [row["event_id"] for row in selected["selected"]])
            logged = (root / "capture-attempts.jsonl").read_text(encoding="utf-8")
            self.assertEqual(len(logged.splitlines()), 1)
            self.assertEqual(len(json.loads(logged)["failures"]), 4)
            audit = audit_captures(root)
            self.assertEqual(audit["sampling_frame_acquisition_grade"], "USER_SUPPLIED_UNVERIFIED_FRAME")
            self.assertEqual(audit["event_clusters_missing"], 4)
            self.assertEqual(audit["completeness_fraction"], 0)
            with self.assertRaisesRegex(EvidenceError, "incomplete event captures"):
                prepare_blind_review(root)

    def test_source_replay_precedes_review_and_tampered_capture_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "phase2"
            self.make_frozen(root)
            def available(req, timeout):
                eid = parse_qs(urlparse(req.full_url).query)["eventid"][0]
                return FakeReply(synthetic_event(eid), req.full_url)
            acquired = capture_selected(root, opener=available, delay_seconds=0)
            self.assertEqual(acquired["completion"], "ALL_SELECTED_CAPTURED")
            audit = audit_captures(root)
            self.assertEqual(audit["event_clusters_captured"], 4)
            self.assertEqual(audit["event_clusters_missing"], 0)
            self.assertEqual(audit["completeness_fraction"], 1.0)
            self.assertEqual(audit["source_quality"]["distinct_verified_response_hashes"], 4)
            self.assertGreater(audit["source_quality"]["origin_product_versions_in_visible_chains"], 0)
            first_receipt = next((root / "captures").glob("*.receipt.json"))
            original_receipt = first_receipt.read_bytes()
            altered_receipt = json.loads(original_receipt)
            altered_receipt["http_status_observed"] = None
            first_receipt.write_text(json.dumps(altered_receipt), encoding="utf-8")
            with self.assertRaisesRegex(EvidenceError, "strict observed HTTP 200"):
                audit_captures(root)
            first_receipt.write_bytes(original_receipt)
            file = root / "captures" / audit["captures"][0]["raw_file"]
            file.write_bytes(b"tampered fixture")
            with self.assertRaisesRegex(EvidenceError, "differs from capture receipt"):
                audit_captures(root)

    def test_blind_packet_has_no_predictions_and_human_review_is_not_auto_fabricated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "phase2"
            self.make_frozen(root, synthetic_transport_receipt=True)
            def available(req, timeout):
                eid = parse_qs(urlparse(req.full_url).query)["eventid"][0]
                return FakeReply(synthetic_event(eid), req.full_url)
            capture_selected(root, opener=available, delay_seconds=0)
            status = prepare_blind_review(root)
            self.assertFalse(status["human_labeling_conducted"])
            self.assertEqual(status["cases"], 32)
            self.assertEqual(status["event_clusters"], 4)
            self.assertEqual(status["selected_event_products_with_earlier_included_version"]
                             + status["selected_event_products_without_earlier_included_version"], 4)
            self.assertEqual(status["source_only_workbook"], "reviewer-workbook.html")
            view_path = root / "review" / "reviewer-workbook.html"
            view = view_path.read_bytes()
            self.assertEqual(status["workbook_sha256"], hashlib.sha256(view).hexdigest())
            self.assertEqual(view.count(b'<article id="event-'), 4)
            self.assertIn(b'<table><caption>', view)
            self.assertIn(b'scope="col"', view)
            self.assertIn(b'188.422', view)
            self.assertIn(b'191', view)
            self.assertIn(b"default-src 'none'", view)
            self.assertNotIn(b'<script', view.lower())
            self.assertNotIn(b'SUPPORTED', view)
            self.assertNotIn(b'predicted_verdict', view)
            self.assertTrue(all(row["case_id"].encode() in view for row in _packet_rows(root)))
            view_path.write_bytes(view + b'<p>injected answer</p>')
            with self.assertRaisesRegex(EvidenceError, "workbook has changed"):
                evaluate_blind_review(root)
            view_path.write_bytes(view)
            source_only = deepcopy(audit_captures(root)["captures"])
            original_rows = _packet_rows(root)
            first_row = original_rows[0]
            chosen = next(chain for chain in source_only[0]["parsed"]["chains"]
                          if (chain["source"], chain["type"], chain["code"]) ==
                          (first_row["source"], first_row["product_type"], first_row["code"]))
            chosen["versions"][-1]["reported_properties"]["untrusted"] = '<script>alert("x")</script>'
            clean_html = render_review_workbook(original_rows, source_only,
                                                 selection_sha256=audit_captures(root)["selection_sha256"],
                                                 frame_grade="RECORDED_OFFICIAL_HTTPS_HTTP_200_LOCALLY_UNATTESTED")
            self.assertIn(b'&lt;script&gt;', clean_html)
            self.assertNotIn(b'<script', clean_html.lower())
            packet = (root / "review" / "cases-no-engine-verdicts.csv").read_text()
            self.assertNotIn("predicted", packet.lower())
            self.assertNotIn("verdict", packet.lower())
            self.assertEqual(len(_packet_rows(root)), 32)
            with self.assertRaises(EvidenceError):
                evaluate_blind_review(root)
            with self.assertRaisesRegex(EvidenceError, "overwritten"):
                prepare_blind_review(root)

            # This label population happens ONLY inside a SYNTHETIC TEST.
            # It is not human evidence and can never be shipped as Phase 2 data.
            sources = {x["event_id"]: x for x in audit_captures(root)["captures"]}
            with (root / "review" / "cases-no-engine-verdicts.csv").open(
                    "r", encoding="utf-8", newline="") as packet_file:
                packet_rows = list(csv.DictReader(packet_file))
            predictions = {}
            for row in packet_rows:
                item = sources[row["event_id"]]
                key = (row["event_id"], row["code"], row["update_millis"])
                if key not in predictions:
                    pp = make_passport(item["raw_body"], item["source_url"], item["captured_at"],
                                       "official-api", row["source"], row["product_type"],
                                       row["code"], int(row["update_millis"]), version=4)
                    predictions[key] = {claim["id"]: claim["verdict"] for claim in pp["claims"]}
            for file_name, reviewer_id in (("reviewer-a.csv", "synthetic-a"),
                                           ("reviewer-b.csv", "synthetic-b")):
                path = root / "review" / file_name
                with path.open("w", encoding="utf-8", newline="") as file:
                    writer = csv.DictWriter(file, fieldnames=("case_id", "reviewer_id", "verdict",
                                                               "annotation_protocol_id"))
                    writer.writeheader()
                    for row in packet_rows:
                        key = (row["event_id"], row["code"], row["update_millis"])
                        writer.writerow({"case_id": row["case_id"], "reviewer_id": reviewer_id,
                                         "verdict": predictions[key][row["claim_id"]],
                                         "annotation_protocol_id": ANNOTATION_PROTOCOL_ID})
            with (root / "review" / "adjudication.csv").open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=("case_id", "adjudicated_verdict",
                                                           "adjudicator_id", "rationale"))
                writer.writeheader()
                for row in packet_rows:
                    key = (row["event_id"], row["code"], row["update_millis"])
                    writer.writerow({"case_id": row["case_id"],
                                     "adjudicated_verdict": predictions[key][row["claim_id"]],
                                     "adjudicator_id": "synthetic-adjudicator", "rationale": ""})
            evaluation = evaluate_blind_review(root)
            self.assertEqual(evaluation["assessment_units"], 32)
            self.assertEqual(evaluation["independent_event_cluster_candidates"], 4)
            self.assertEqual(evaluation["false_supported"], 0)
            self.assertFalse(evaluation["external_expert_credentials_independently_verified"])
            self.assertFalse(evaluation["blinding_verified_by_independent_observer"])
            self.assertIn("source_change", evaluation["claim_family_separation"]["families"])
            reviewer_a = root / "review" / "reviewer-a.csv"
            original_a = reviewer_a.read_bytes()
            reviewer_a.write_bytes(original_a.replace(ANNOTATION_PROTOCOL_ID.encode(), b"changed-later", 1))
            with self.assertRaisesRegex(EvidenceError, "exact frozen preregistered"):
                evaluate_blind_review(root)
            reviewer_a.write_bytes(original_a)
            adjudication = root / "review" / "adjudication.csv"
            content = adjudication.read_text(encoding="utf-8")
            adjudication.write_text(content.replace("synthetic-adjudicator", "different-adjudicator", 1), encoding="utf-8")
            with self.assertRaisesRegex(EvidenceError, "consistent across all cases"):
                evaluate_blind_review(root)
            adjudication.write_text(content, encoding="utf-8")
            adjudication.write_text(content.replace("synthetic-adjudicator", "synthetic-a"), encoding="utf-8")
            with self.assertRaisesRegex(EvidenceError, "Adjudicator must be distinct"):
                evaluate_blind_review(root)


if __name__ == "__main__":
    unittest.main()
