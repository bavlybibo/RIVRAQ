"""Prospective, source-bound held-out ComCat validation workflow.

No actual independent human verdicts or unseen source captures are bundled.
The code only freezes raw external input, excludes ALL development-exposed
event IDs, collects exact official bytes, builds prediction-blind review
packets, then replays claims *after* distinct reviewer labels are supplied.
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import time
from rivraq.claim_passport import make_passport
from rivraq.comcat_revisions import KEY_PATTERN, official_query, parse_comcat_archive
from rivraq.human_validation import development_event_ids, evaluate_external_labels
from rivraq.official_http import fetch_exact_json, validate_local_utc_clock
from rivraq.research_capture import capture_event
from rivraq.review_workbook import QUESTIONS, render_review_workbook
from rivraq.science import EvidenceError


FRAME_MAX_BYTES = 5_000_000
REVIEW_CLAIMS = (
    "raw_body_integrity", "same_product_revision", "tracked_property_revision",
    "origin_estimate_revision", "reconstructed_whole_event_history",
    "statistically_significant_relocation", "upstream_publisher_authentication",
    "linked_product_contents_analysed",
)
REVIEW_COLUMNS = ("case_id", "event_id", "source", "product_type", "code",
                  "update_millis", "claim_id", "source_url", "source_sha256",
                  "source_json_pointer", "earlier_json_pointer", "raw_file")
LABEL_COLUMNS = ("case_id", "reviewer_id", "verdict", "annotation_protocol_id")
ADJUDICATION_COLUMNS = ("case_id", "adjudicated_verdict", "adjudicator_id", "rationale")
ANNOTATION_PROTOCOL_ID = "RIVRAQ-P2-DEC2026-V2"
PROSPECTIVE_START = "2026-12-05"
PROSPECTIVE_END = "2026-12-11"  # Exclusive: includes all of December 10 UTC.
PROSPECTIVE_SEED = "RIVRAQ-PHASE2-DEC2026-v2"
PROSPECTIVE_TARGET = 24
WINDOW_PATTERN = re.compile(r"^\d{4}-\d\d-\d\d$")


def _canonical(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                       separators=(",", ":")) + "\n").encode("utf-8")


def frame_url(start: str, end: str) -> str:
    """UTC date interval [start, end); keep the finite 2,000-row response cap."""
    for value in (start, end):
        if not WINDOW_PATTERN.fullmatch(value):
            raise EvidenceError("Frame dates must be UTC YYYY-MM-DD")
        try:
            datetime.fromisoformat(value)
        except ValueError as exc:
            raise EvidenceError("Invalid UTC frame calendar date") from exc
    if start >= end or (datetime.fromisoformat(end) - datetime.fromisoformat(start)).days > 10:
        raise EvidenceError("Holdout frame must be a positive UTC interval of at most 10 days")
    return ("https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson"
            f"&starttime={start}T00%3A00%3A00&endtime={end}T00%3A00%3A00"
            "&minmagnitude=4.5&orderby=time&limit=2000")


def download_frame(start: str, end: str, *, opener=None) -> tuple[bytes, dict]:
    """Actual official response required; no generated substitutes or fallback."""
    url = frame_url(start, end)
    body, transport = fetch_exact_json(url, timeout=20, max_bytes=FRAME_MAX_BYTES,
                                       user_agent="RIVRAQ-research/0.22 (prospective holdout frame)",
                                       opener=opener)
    return body, {"url": url, "status": transport["status"], "headers_recorded": transport["headers"],
                  "local_captured_at": datetime.now(timezone.utc).isoformat(),
                  "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body),
                  "http_method": "GET", "redirect_followed": transport["redirect_followed"],
                  "publisher_signature_verified": False}


def make_selection(raw: bytes, *, start: str, end: str, seed: str,
                   max_events: int, source_url: str, source_receipt: dict | None = None) -> dict:
    if source_url != frame_url(start, end):
        raise EvidenceError("Sampling source URL differs from the exact preregistered official frame")
    if not isinstance(seed, str) or not seed.strip() or len(seed) > 200:
        raise EvidenceError("A nonempty fixed sampling seed is required")
    if type(max_events) is not int or not 4 <= max_events <= 200:
        raise EvidenceError("Holdout target must be 4–200 event clusters")
    if not raw or len(raw) > FRAME_MAX_BYTES:
        raise EvidenceError("Missing or oversized original source sampling frame")
    try:
        feed = json.loads(raw, parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite")))
    except (ValueError, UnicodeError) as exc:
        raise EvidenceError("Sampling frame is not strict JSON") from exc
    if not isinstance(feed, dict) or feed.get("type") != "FeatureCollection" or not isinstance(feed.get("features"), list):
        raise EvidenceError("Sampling frame must be one original GeoJSON FeatureCollection")
    if len(feed["features"]) >= 2000:
        raise EvidenceError("Query hit 2,000-row cap; expand/partition frame before defining holdout")
    start_ms = int(datetime.fromisoformat(start).replace(tzinfo=timezone.utc).timestamp() * 1000)
    end_ms = int(datetime.fromisoformat(end).replace(tzinfo=timezone.utc).timestamp() * 1000)
    already_exposed = development_event_ids()
    seen = set()
    eligible = 0
    skip = {"invalid_record": 0, "exposed_in_development": 0}
    groups: dict[str, list[dict]] = {}
    for entry in feed["features"]:
        if not isinstance(entry, dict) or entry.get("type") != "Feature":
            skip["invalid_record"] += 1
            continue
        eid, props, geometry = entry.get("id"), entry.get("properties"), entry.get("geometry")
        if not isinstance(eid, str) or not KEY_PATTERN.fullmatch(eid):
            skip["invalid_record"] += 1
            continue
        if eid in seen:
            raise EvidenceError("Sampling frame contains duplicate event IDs; do not sample mixed grain")
        seen.add(eid)
        if eid in already_exposed:
            skip["exposed_in_development"] += 1
            continue
        coordinates = geometry.get("coordinates") if isinstance(geometry, dict) else None
        mag = props.get("mag") if isinstance(props, dict) else None
        time_ms = props.get("time") if isinstance(props, dict) else None
        if (not isinstance(coordinates, list) or len(coordinates) < 2
            or any(type(value) not in (int, float) or not math.isfinite(value) for value in coordinates[:2])
            or not -180 <= coordinates[0] <= 180 or not -90 <= coordinates[1] <= 90
            or type(mag) not in (int, float) or not math.isfinite(mag) or mag < 4.5
            or type(time_ms) is not int or not start_ms <= time_ms < end_ms):
            skip["invalid_record"] += 1
            continue
        magnitude_band = "4.5-5.4" if mag < 5.5 else "5.5-6.4" if mag < 6.5 else "6.5+"
        longitude_band = "western" if coordinates[0] < 0 else "eastern"
        stratum = magnitude_band + "/" + longitude_band
        groups.setdefault(stratum, []).append({"event_id": eid, "stratum": stratum,
                                               "magnitude": float(mag), "event_time_ms": time_ms})
        eligible += 1
    for choices in groups.values():
        choices.sort(key=lambda x: hashlib.sha256((seed + ":" + x["event_id"]).encode()).hexdigest())
    eligible_by_stratum = {stratum: len(values) for stratum, values in sorted(groups.items())}
    selected = []
    while len(selected) < max_events and any(groups.values()):
        for stratum in sorted(groups):
            if groups[stratum] and len(selected) < max_events:
                selected.append(groups[stratum].pop(0))
    unverified_receipt = {"http_headers_preserved": False,
                          "capture_origin": "user-supplied file; upstream identity not authenticated"}
    if source_receipt is not None:
        if not isinstance(source_receipt, dict):
            raise EvidenceError("Sampling frame capture receipt must be a JSON object")
        if source_receipt != unverified_receipt:
            if source_receipt.get("sha256") != hashlib.sha256(raw).hexdigest() or source_receipt.get("url") != source_url:
                raise EvidenceError("Source frame receipt checksum/URL disagrees with actual raw bytes")
            if (type(source_receipt.get("status")) is not int or source_receipt["status"] != 200
                or source_receipt.get("http_method") != "GET"
                or source_receipt.get("redirect_followed") is not False
                or not isinstance(source_receipt.get("local_captured_at"), str)
                or not source_receipt["local_captured_at"].strip()
                or not isinstance(source_receipt.get("headers_recorded"), dict)
                or source_receipt.get("publisher_signature_verified") is not False):
                raise EvidenceError("Sampling frame receipt lacks a complete observed HTTP 200 acquisition trail")
            validate_local_utc_clock(source_receipt["local_captured_at"])
            # A feed observed before the exclusive window end is inherently a
            # partial time window. A valid 200 response does not make it a
            # prospective *complete-frame* observation.
            recorded_at = datetime.fromisoformat(
                source_receipt["local_captured_at"].replace("Z", "+00:00"))
            end_utc = datetime.fromisoformat(end).replace(tzinfo=timezone.utc)
            if recorded_at < end_utc:
                raise EvidenceError("Prospective frame captured before the UTC sampling window ended")
    if not selected:
        raise EvidenceError("No eligible new events in frame; no heldout sample can be claimed")
    return {"schema": "rivraq-prospective-heldout-selection-v1",
            "status": "SELECTED_NOT_CAPTURED_NOT_HUMAN_REVIEWED",
            "window_utc": {"start_inclusive": start, "end_exclusive": end},
            "frame": {"official_query_url": source_url, "raw_sha256": hashlib.sha256(raw).hexdigest(),
                      "raw_bytes": len(raw), "raw_feature_count": len(feed["features"]),
                      "source_receipt": source_receipt or unverified_receipt,
                      "source_acquisition_grade": ("RECORDED_OFFICIAL_HTTPS_HTTP_200_LOCALLY_UNATTESTED"
                                                   if source_receipt and source_receipt != unverified_receipt
                                                   else "USER_SUPPLIED_UNVERIFIED_FRAME")},
            "sample": {"seed": seed, "requested_event_clusters": max_events,
                       "eligible_event_clusters": eligible,
                       "selected_event_clusters": len(selected),
                       "skip_reasons": skip,
                       "eligible_by_stratum": eligible_by_stratum,
                       "selected_by_stratum": dict(sorted(Counter(item["stratum"] for item in selected).items())),
                       "stratification": "magnitude class (4.5–5.4, 5.5–6.4, 6.5+) × western/eastern longitude; deterministic SHA-256 ranking and round robin",
                       "sampling_frame_limitation": "USGS M4.5+ events in this UTC window; not representative of all earthquakes"},
            "excluded_known_development_event_ids_sha256": hashlib.sha256(
                _canonical({"ids": sorted(already_exposed)})).hexdigest(),
            "selected": selected,
            "integrity_scope": "Local hashes protect retained bytes. They do not prove a public preregistration date or USGS content signing."}


def freeze_selection(folder: Path, raw: bytes, selection: dict) -> dict:
    """Immutable-on-create local files; caller must anchor the manifest publicly."""
    if folder.exists() and any(folder.iterdir()):
        raise EvidenceError("Freeze directory already contains files; choose a new empty directory")
    folder.mkdir(parents=True, exist_ok=True)
    data = _canonical(selection)
    with (folder / "sampling-frame-original.geojson").open("xb") as file:
        file.write(raw)
    with (folder / "selection.json").open("xb") as file:
        file.write(data)
    with (folder / "selection.sha256").open("x", encoding="ascii") as file:
        file.write(hashlib.sha256(data).hexdigest() + "\n")
    return {"selection_sha256": hashlib.sha256(data).hexdigest(), "folder": str(folder),
            "selected_event_clusters": len(selection["selected"])}


def load_selection(folder: Path) -> dict:
    try:
        data = (folder / "selection.json").read_bytes()
        digest = (folder / "selection.sha256").read_text(encoding="ascii").strip()
        raw = (folder / "sampling-frame-original.geojson").read_bytes()
    except OSError as exc:
        raise EvidenceError("Frozen selection and original sampling frame not available") from exc
    if hashlib.sha256(data).hexdigest() != digest:
        raise EvidenceError("Frozen selection bytes differ from local digest")
    try:
        saved = json.loads(data)
    except (ValueError, UnicodeError) as exc:
        raise EvidenceError("Frozen selection invalid") from exc
    if saved.get("schema") != "rivraq-prospective-heldout-selection-v1":
        raise EvidenceError("Unknown heldout manifest schema")
    if saved["excluded_known_development_event_ids_sha256"] != hashlib.sha256(
            _canonical({"ids": sorted(development_event_ids())})).hexdigest():
        raise EvidenceError("Development exposure exclusion set differs since selection freeze")
    window = saved["window_utc"]
    recreated = make_selection(raw, start=window["start_inclusive"], end=window["end_exclusive"],
                               seed=saved["sample"]["seed"],
                               max_events=saved["sample"]["requested_event_clusters"],
                               source_url=saved["frame"]["official_query_url"],
                               source_receipt=saved["frame"]["source_receipt"])
    if _canonical(recreated) != data:
        raise EvidenceError("Frozen selection no longer reproducible from original exact source bytes")
    return saved


def capture_selected(folder: Path, *, opener=None, delay_seconds: float = 1.0,
                     limit: int | None = None) -> dict:
    selection = load_selection(folder)
    desired = [entry["event_id"] for entry in selection["selected"]]
    if limit is not None and (type(limit) is not int or limit < 1):
        raise EvidenceError("Capture limit must be a positive integer")
    desired = desired[:limit]
    if not 0 <= delay_seconds <= 60:
        raise EvidenceError("Invalid bounded request delay")
    failures, successes = [], []
    for index, eid in enumerate(desired):
        if index and delay_seconds:
            time.sleep(delay_seconds)
        try:
            item = capture_event(eid, folder / "captures", opener=opener)
            successes.append({"event_id": eid,
                              "sha256": item["receipt"]["exact_raw_body_sha256"],
                              "existing_identical_body": item["identical_response_already_saved"]})
        except EvidenceError as exc:
            # Retain the failure, and NEVER substitute an easier event ID.
            failures.append({"event_id": eid, "error": str(exc)[:250]})
    # A full attempted-event list, including failed queries, is retained.
    # Repeated runs append new attempts instead of overwriting earlier records.
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "capture-attempts.jsonl").open("a", encoding="utf-8") as log:
        log.write(_canonical({"attempted_at_local_utc": datetime.now(timezone.utc).isoformat(),
                              "selected_event_ids": desired,
                              "successes": successes, "failures": failures}).decode("utf-8"))
    return {"schema": "rivraq-heldout-acquisition-attempt-v1",
            "requested": len(desired), "captured": successes, "failures": failures,
            "completion": "INCOMPLETE" if failures or len(desired) < len(selection["selected"]) else "ALL_SELECTED_CAPTURED",
            "note": "Attempts are transient output until saved by the caller; no replacements for failed events"}


def audit_captures(folder: Path) -> dict:
    selection = load_selection(folder)
    outcomes = []
    for entry in selection["selected"]:
        eid = entry["event_id"]
        matches = sorted((folder / "captures").glob(f"{eid}_*.receipt.json"))
        if not matches:
            outcomes.append({"event_id": eid, "status": "MISSING_CAPTURE"})
            continue
        if len(matches) != 1:
            raise EvidenceError("Multiple ungoverned receipts for one heldout event ID")
        receipt = json.loads(matches[0].read_text(encoding="utf-8"))
        if (receipt.get("event_id") != eid or receipt.get("source_url") != official_query(eid)
            or receipt.get("request_comcat_query_mode") != "SUPERSEDED_AND_DELETED_PRODUCT_HISTORY"):
            raise EvidenceError("Heldout receipt has wrong event or query scope")
        if (type(receipt.get("http_status_observed")) is not int
            or receipt["http_status_observed"] != 200 or receipt.get("http_method") != "GET"
            or receipt.get("redirect_followed") is not False
            or receipt.get("effective_url_observed") != official_query(eid)
            or receipt.get("publisher_signature_verified") is not False
            or not isinstance(receipt.get("http_response_headers_recorded"), dict)):
            raise EvidenceError("Heldout source lacks a strict observed HTTP 200 exact-URL no-redirect receipt")
        validate_local_utc_clock(receipt.get("acquired_at_utc"))
        name = receipt.get("raw_file")
        if not isinstance(name, str) or Path(name).name != name:
            raise EvidenceError("Heldout receipt has unsafe source filename")
        raw = (folder / "captures" / name).read_bytes()
        if (hashlib.sha256(raw).hexdigest() != receipt.get("exact_raw_body_sha256")
            or len(raw) != receipt.get("exact_raw_body_bytes")):
            raise EvidenceError("Heldout original response differs from capture receipt")
        parsed = parse_comcat_archive(raw, official_query(eid), receipt["acquired_at_utc"], "official-api")
        if parsed["event_id"] != eid or parsed["distinct_product_versions"] != receipt["nested_product_versions"]:
            raise EvidenceError("Heldout source receipt and ComCat parsed units disagree")
        outcomes.append({"event_id": eid, "status": "CAPTURE_HASH_VERIFIED",
                         "raw_sha256": parsed["raw_sha256"], "raw_file": name,
                         "captured_at": receipt["acquired_at_utc"],
                         "source_url": receipt["source_url"],
                         "nested_versions": parsed["distinct_product_versions"],
                         "revision_chains": parsed["genuine_version_chains"],
                         "deleted_product_versions": parsed["deleted_product_versions"],
                         "raw_body": raw, "parsed": parsed})
    total = len(outcomes)
    complete = sum(item["status"] == "CAPTURE_HASH_VERIFIED" for item in outcomes)
    valid = [item for item in outcomes if item["status"] == "CAPTURE_HASH_VERIFIED"]
    origin_versions = [version for item in valid for chain in item["parsed"]["chains"]
                       if chain["type"] == "origin" for version in chain["versions"]]
    location_present = sum(all(version["reported_field_states"][field] == "PRESENT"
                               for field in ("latitude", "longitude")) for version in origin_versions)
    magnitude_with_method = sum(version["reported_field_states"]["magnitude"] == "PRESENT"
                                and any(version["reported_method_field_states"][field] == "PRESENT"
                                        for field in ("magnitude-type", "magnitudeType", "magnitude-method"))
                                for version in origin_versions)
    return {"selection_sha256": (folder / "selection.sha256").read_text().strip(),
            "sampling_frame_acquisition_grade": selection["frame"]["source_acquisition_grade"],
            "event_clusters_targeted": total, "event_clusters_captured": complete,
            "event_clusters_missing": total - complete,
            "completeness_fraction": complete / total if total else None,
            "status": "COMPLETE_UNREVIEWED" if total and total == complete else "INCOMPLETE",
            "source_quality": {
                "source_response_grain": "one original event-response body per selected event",
                "distinct_verified_response_hashes": len({item["raw_sha256"] for item in valid}),
                "events_with_no_superseded_chains": sum(item["revision_chains"] == 0 for item in valid),
                "events_with_deleted_product_versions": sum(item["deleted_product_versions"] > 0 for item in valid),
                "origin_product_versions_in_visible_chains": len(origin_versions),
                "origin_versions_with_latitude_and_longitude_present": location_present,
                "origin_versions_with_reported_magnitude_and_type": magnitude_with_method,
                "metric_denominator_caveat": (
                    "Origin product versions are nested correlated records, not independent earthquakes; "
                    "parser exposes at most 120 chains per event and these counts have that bounded scope.")},
            "captures": outcomes}


def _packet_rows(folder: Path, *, audit: dict | None = None) -> list[dict]:
    if audit is None:
        audit = audit_captures(folder)
    if audit["status"] != "COMPLETE_UNREVIEWED":
        raise EvidenceError("Cannot generate an unbiased review packet from incomplete event captures")
    rows = []
    for event in audit["captures"]:
        chains = event["parsed"]["chains"]
        if not chains:
            raise EvidenceError("Selected event has no eligible products; retain as documented selection failure")
        # Choose one pre-specified chain per event, independent of verdicts.
        # Parsing product types is necessary for presentation; no Claim Engine
        # output is consulted while building reviewer packets.
        chosen = next((chain for chain in chains if chain["type"] == "origin"), chains[0])
        latest = chosen["versions"][-1]
        for claim_id in REVIEW_CLAIMS:
            material = f"{event['event_id']}|{chosen['source']}|{chosen['type']}|{chosen['code']}|{latest['update_millis']}|{claim_id}"
            rows.append({"case_id": hashlib.sha256(material.encode()).hexdigest()[:24],
                         "event_id": event["event_id"], "source": chosen["source"],
                         "product_type": chosen["type"], "code": chosen["code"],
                         "update_millis": latest["update_millis"], "claim_id": claim_id,
                         "source_url": event["source_url"], "source_sha256": event["raw_sha256"],
                         "source_json_pointer": latest["source_json_pointer"],
                         "earlier_json_pointer": (chosen["versions"][-2]["source_json_pointer"]
                                                  if len(chosen["versions"]) > 1 else ""),
                         "raw_file": event["raw_file"]})
    if len({r["case_id"] for r in rows}) != len(rows):
        raise EvidenceError("Packet case identifier collision")
    return rows


def _write_csv(path: Path, columns: tuple[str, ...], rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def prepare_blind_review(folder: Path) -> dict:
    audit = audit_captures(folder)
    rows = _packet_rows(folder, audit=audit)
    if set(REVIEW_CLAIMS) != set(QUESTIONS):
        raise EvidenceError("Reviewer workbook question vocabulary differs from the preregistered claim inventory")
    frame_grade = audit["sampling_frame_acquisition_grade"]
    try:
        require_prospective_protocol(load_selection(folder))
    except EvidenceError:
        frame_grade = "PRACTICE_ONLY_PROTOCOL_MISMATCH"
    workbook = render_review_workbook(rows, audit["captures"],
                                      selection_sha256=audit["selection_sha256"],
                                      frame_grade=frame_grade)
    output = folder / "review"
    output.mkdir(exist_ok=True)
    if any(output.iterdir()):
        raise EvidenceError("Existing reviewer files must never be overwritten")
    _write_csv(output / "cases-no-engine-verdicts.csv", REVIEW_COLUMNS, rows)
    for name in ("reviewer-a.csv", "reviewer-b.csv"):
        _write_csv(output / name, LABEL_COLUMNS, [{"case_id": row["case_id"], "reviewer_id": "",
                                                   "verdict": "", "annotation_protocol_id": ""} for row in rows])
    _write_csv(output / "adjudication.csv", ADJUDICATION_COLUMNS,
               [{"case_id": row["case_id"], "adjudicated_verdict": "",
                 "adjudicator_id": "", "rationale": ""} for row in rows])
    with (output / "reviewer-workbook.html").open("xb") as file:
        file.write(workbook)
    with (output / "reviewer-workbook.sha256").open("x", encoding="ascii") as file:
        file.write(hashlib.sha256(workbook).hexdigest() + "\n")
    targets = {row["event_id"]: row for row in rows}
    with_prior = sum(bool(row["earlier_json_pointer"]) for row in targets.values())
    return {"status": "PACKETS_READY_LABELS_BLANK", "cases": len(rows),
            "event_clusters": len(rows) // len(REVIEW_CLAIMS),
            "selected_event_products_with_earlier_included_version": with_prior,
            "selected_event_products_without_earlier_included_version": len(targets) - with_prior,
            "human_labeling_conducted": False, "review_folder": str(output),
            "source_only_workbook": "reviewer-workbook.html",
            "workbook_sha256": hashlib.sha256(workbook).hexdigest()}


def _csv_index(path: Path, fields: tuple[str, ...]) -> dict[str, dict]:
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if set(reader.fieldnames or []) != set(fields):
            raise EvidenceError(f"Reviewer file fields differ from protocol: {path.name}")
        records = list(reader)
    index = {}
    for row in records:
        key = row["case_id"]
        if not key or key in index:
            raise EvidenceError("Duplicate/empty reviewer case identifier")
        index[key] = row
    return index


def require_prospective_protocol(selection: dict) -> None:
    """Generic/historical selection replay is not prospective score admission."""
    if (selection.get("window_utc") != {"start_inclusive": PROSPECTIVE_START,
                                       "end_exclusive": PROSPECTIVE_END}
            or selection.get("sample", {}).get("seed") != PROSPECTIVE_SEED
            or selection.get("sample", {}).get("requested_event_clusters") != PROSPECTIVE_TARGET):
        raise EvidenceError("Selection differs from the frozen December prospective protocol; historical or custom frames are practice only")


def evaluate_blind_review(folder: Path) -> dict:
    # An HTTP-unattested user file can be explored and used for practice
    # packets, but it is NOT an authenticated prospective sampling frame.
    frozen = load_selection(folder)
    if frozen["frame"].get("source_acquisition_grade") != "RECORDED_OFFICIAL_HTTPS_HTTP_200_LOCALLY_UNATTESTED":
        raise EvidenceError("Unverified sampling frame cannot be scored as a prospective official-source heldout benchmark")
    require_prospective_protocol(frozen)
    audit = audit_captures(folder)
    current_rows = _packet_rows(folder, audit=audit)
    expected_workbook = render_review_workbook(current_rows, audit["captures"],
                                               selection_sha256=audit["selection_sha256"],
                                               frame_grade=audit["sampling_frame_acquisition_grade"])
    try:
        stored_workbook = (folder / "review" / "reviewer-workbook.html").read_bytes()
        recorded_digest = (folder / "review" / "reviewer-workbook.sha256").read_text(
            encoding="ascii").strip()
    except OSError as exc:
        raise EvidenceError("Frozen source-only reviewer workbook is missing") from exc
    if (stored_workbook != expected_workbook
        or recorded_digest != hashlib.sha256(expected_workbook).hexdigest()):
        raise EvidenceError("Source-only reviewer workbook has changed since capture; do not score labels")
    packet = _csv_index(folder / "review" / "cases-no-engine-verdicts.csv", REVIEW_COLUMNS)
    current = {r["case_id"]: r for r in current_rows}
    if packet != {k: {field: str(val) for field, val in row.items()}
                  for k, row in current.items()}:
        raise EvidenceError("Reviewer case packet changed or disagrees with retained source corpus")
    a = _csv_index(folder / "review" / "reviewer-a.csv", LABEL_COLUMNS)
    b = _csv_index(folder / "review" / "reviewer-b.csv", LABEL_COLUMNS)
    adjudicated = _csv_index(folder / "review" / "adjudication.csv", ADJUDICATION_COLUMNS)
    if not (packet.keys() == a.keys() == b.keys() == adjudicated.keys()):
        raise EvidenceError("All reviewer and adjudicator files must cover exactly the frozen cases")
    rows = []
    adjudicator_identity = None
    for key, case in packet.items():
        first, second, final = a[key], b[key], adjudicated[key]
        if (first["annotation_protocol_id"] != ANNOTATION_PROTOCOL_ID
                or second["annotation_protocol_id"] != ANNOTATION_PROTOCOL_ID):
            raise EvidenceError("Reviewers must cite the exact frozen preregistered annotation protocol ID")
        if not final["adjudicator_id"] or (first["verdict"] != second["verdict"] and not final["rationale"].strip()):
            raise EvidenceError("Adjudicator identity and conflict rationale are required")
        if final["adjudicator_id"] in {first["reviewer_id"], second["reviewer_id"]}:
            raise EvidenceError("Adjudicator must be distinct from both primary reviewers")
        if adjudicator_identity is None:
            adjudicator_identity = final["adjudicator_id"]
        elif final["adjudicator_id"] != adjudicator_identity:
            raise EvidenceError("Adjudicator identity must be consistent across all cases")
        rows.append({**{field: case[field] for field in
                        ("case_id", "event_id", "source", "product_type", "code", "claim_id")},
                     "update_millis": int(case["update_millis"]),
                     "reviewer_a": first["reviewer_id"], "reviewer_b": second["reviewer_id"],
                     "reviewer_a_verdict": first["verdict"],
                     "reviewer_b_verdict": second["verdict"],
                     "adjudicated_verdict": final["adjudicated_verdict"],
                     "annotation_protocol_id": first["annotation_protocol_id"]})
    sources = {item["event_id"]: item for item in audit["captures"]}
    cache = {}

    def predict(row: dict) -> str:
        event = sources[row["event_id"]]
        selector = (row["event_id"], row["source"], row["product_type"],
                    row["code"], row["update_millis"])
        if selector not in cache:
            passport = make_passport(event["raw_body"], event["source_url"], event["captured_at"],
                                     "official-api", row["source"], row["product_type"],
                                     row["code"], row["update_millis"], version=4)
            cache[selector] = {x["id"]: x["verdict"] for x in passport["claims"]}
        return cache[selector][row["claim_id"]]

    result = evaluate_external_labels(rows, predict, development_events=development_event_ids())
    return {**result, "phase2_selection_sha256": audit["selection_sha256"],
            "capture_complete": True, "review_identity_is_self_reported": True,
            "external_expert_credentials_independently_verified": False,
            "blinding_verified_by_independent_observer": False,
            "note": "Reviewer labels and evidence packet are retained; protocol compliance and reviewer independence cannot be established by code."}


def _public_audit(result: dict) -> dict:
    return {key: value for key, value in result.items() if key != "captures"} | {
        "captures": [{key: value for key, value in row.items() if key not in {"raw_body", "parsed"}}
                     for row in result["captures"]]}


def main() -> None:
    parser = argparse.ArgumentParser(description="Source-bound external validation, without invented labels")
    parser.add_argument("--root", type=Path, default=Path(".rivraq-private/phase2"))
    sub = parser.add_subparsers(dest="action", required=True)
    frame = sub.add_parser("fetch-frame", help="Official live bounded HTTP frame; requires internet")
    frame.add_argument("--start", required=True)
    frame.add_argument("--end", required=True)
    frame.add_argument("--out", type=Path, required=True)
    freeze = sub.add_parser("freeze", help="Freeze an independently saved original frame")
    freeze.add_argument("--frame", type=Path, required=True)
    freeze.add_argument("--start", required=True)
    freeze.add_argument("--end", required=True)
    freeze.add_argument("--seed", default=PROSPECTIVE_SEED)
    freeze.add_argument("--n", type=int, default=24)
    sub.add_parser("acquire", help="Fetch selected ComCat event histories; never replace failures")
    sub.add_parser("audit", help="Verify saved source bytes and give true sample denominators")
    sub.add_parser("review-packets", help="Create prediction-blind blank human reviewer files")
    sub.add_parser("evaluate", help="Only after two real external reviewers and adjudication")
    args = parser.parse_args()
    if args.action == "fetch-frame":
        body, receipt = download_frame(args.start, args.end)
        args.out.mkdir(parents=True, exist_ok=False)
        (args.out / "official-frame.geojson").write_bytes(body)
        (args.out / "official-frame.receipt.json").write_bytes(_canonical(receipt))
        result = {"status": "ACTUAL_FRAME_SAVED_NOT_YET_FROZEN", **receipt}
    elif args.action == "freeze":
        raw = args.frame.read_bytes()
        metadata = args.frame.with_name("official-frame.receipt.json")
        receipt = json.loads(metadata.read_bytes()) if metadata.is_file() else None
        selection = make_selection(raw, start=args.start, end=args.end,
                                   seed=args.seed, max_events=args.n,
                                   source_url=frame_url(args.start, args.end),
                                   source_receipt=receipt)
        result = freeze_selection(args.root, raw, selection)
    elif args.action == "acquire":
        result = capture_selected(args.root)
    elif args.action == "audit":
        result = _public_audit(audit_captures(args.root))
    elif args.action == "review-packets":
        result = prepare_blind_review(args.root)
    else:
        result = evaluate_blind_review(args.root)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
