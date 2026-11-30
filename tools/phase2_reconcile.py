"""Verify the web-scout ZIP and reconcile it with *separately* captured HTTP bytes.

Local hash equivalence is NOT evidence that USGS signed either representation.
Exact-byte, parsed-JSON and ComCat-product comparisons are separate questions.
Never turn an absent or changed source into a claimed validated case.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import time
import zipfile

from rivraq.comcat_revisions import MAX_COMCAT_BYTES, official_query, parse_comcat_archive
from rivraq.human_validation import development_event_ids
from rivraq.official_http import validate_local_utc_clock
from rivraq.phase2_holdout import frame_url, make_selection
from rivraq.research_capture import capture_event
from rivraq.science import EvidenceError
from rivraq.tools import phase2_web_scout as scout
from rivraq.tools.phase2_web_view import render as render_explorer


MAX_PACKAGE_UNCOMPRESSED = 50_000_000


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _decode_json(data: bytes) -> dict:
    try:
        item = json.loads(data, parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite")))
    except (UnicodeError, ValueError) as exc:
        raise EvidenceError("Transcript / capture contains invalid strict JSON") from exc
    if not isinstance(item, dict):
        raise EvidenceError("Expected JSON object")
    return item


def _canonical_json(item: dict) -> bytes:
    try:
        return json.dumps(item, ensure_ascii=False, sort_keys=True, allow_nan=False,
                          separators=(",", ":")).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise EvidenceError("Unexpected noncanonical JSON value") from exc


def _product_index(item: dict) -> dict[tuple[str, str, str, int], str]:
    products = item.get("properties", {}).get("products", {})
    if not isinstance(products, dict):
        raise EvidenceError("Event products must be a structured object")
    result = {}
    for category, versions in products.items():
        if not isinstance(category, str) or not isinstance(versions, list):
            raise EvidenceError("Invalid category/version structure")
        for version in versions:
            if not isinstance(version, dict):
                raise EvidenceError("Invalid product-version object")
            key = (version.get("source"), category, version.get("code"), version.get("updateTime"))
            if (not isinstance(key[0], str) or not isinstance(key[2], str)
                    or type(key[3]) is not int):
                raise EvidenceError("Product lacks unique source/type/code/updateTime identity")
            if key in result:
                raise EvidenceError("Duplicate product identity cannot be reconciled unambiguously")
            result[key] = _digest(_canonical_json(version))
    return result


def verify_web_package(path: Path) -> tuple[dict, dict[str, bytes]]:
    """Full member/inventory/selection/case/count replay, never a trust claim."""
    if not path.is_file():
        raise EvidenceError("Web research package missing")
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        if (len(infos) > 128 or sum(i.file_size for i in infos) > MAX_PACKAGE_UNCOMPRESSED
                or len({i.filename for i in infos}) != len(infos)):
            raise EvidenceError("Duplicate, oversized, or excessive archive members")
        for info in infos:
            name = PurePosixPath(info.filename)
            file_mode = info.external_attr >> 16
            if (name.is_absolute() or ".." in name.parts or "\\" in info.filename
                    or info.is_dir() or stat.S_ISLNK(file_mode)
                    or stat.S_IFMT(file_mode) not in (0, stat.S_IFREG)):
                raise EvidenceError("Unsafe archive member name/type")
        files = {info.filename: archive.read(info) for info in infos}

    manifest = _decode_json(files.get("PACKAGE_MANIFEST.json", b""))
    if (manifest.get("schema") != "rivraq-browser-transcript-package-manifest-v1"
            or manifest.get("source_grade") != scout.SOURCE_GRADE
            or manifest.get("does_not_authenticate_upstream_publisher") is not True):
        raise EvidenceError("Archive source grade is missing or overstated")
    rows = manifest.get("files")
    if (not isinstance(rows, list) or len(rows) != len(files) - 1
            or {entry.get("path") for entry in rows if isinstance(entry, dict)}
            != set(files) - {"PACKAGE_MANIFEST.json"}):
        raise EvidenceError("ZIP member inventory incomplete")
    for entry in rows:
        if (not isinstance(entry, dict) or type(entry.get("bytes")) is not int
                or entry["bytes"] != len(files[entry["path"]])
                or entry.get("sha256") != _digest(files[entry["path"]])):
            raise EvidenceError("ZIP stored transcript differs from its declared digest/size")

    selection = _decode_json(files.get("selection-frame/selection.json", b""))
    frame = files.get("selection-frame/USGS_BROWSER_TRANSCRIPT.geojson", b"")
    if not frame:
        raise EvidenceError("Missing web sampling frame")
    window = selection.get("window_utc", {})
    original = make_selection(frame, start=window.get("start_inclusive", ""),
                              end=window.get("end_exclusive", ""),
                              seed=scout.SEED, max_events=scout.TARGET,
                              source_url=frame_url(scout.FRAME_START, scout.FRAME_END))
    # v0.19 web-only archives predate the explicit acquisition-grade field
    # added to the selection manifest in v0.22. They were always unverified
    # browser transcripts; replay that *historical schema* without rewriting
    # frozen bytes or silently upgrading their provenance.
    if "source_acquisition_grade" not in selection.get("frame", {}):
        original["frame"].pop("source_acquisition_grade", None)
    if selection != original:
        raise EvidenceError("Web sample differs from deterministic protocol selection")
    expected = [row["event_id"] for row in selection["selected"]]
    if len(expected) != scout.TARGET or set(expected) & development_event_ids():
        raise EvidenceError("Missing cases or leakage into development events")
    expected_files = {"PACKAGE_MANIFEST.json", "OPEN_PHASE2_CORPUS.html",
                      "README_AND_EVIDENCE_LIMITS.md",
                      "source-quality-and-scope.json", "selection-frame/selection.json",
                      "selection-frame/USGS_BROWSER_TRANSCRIPT.geojson"}
    expected_files.update(f"cases/{eid}.browser-extracted.geojson" for eid in expected)
    if set(files) != expected_files:
        raise EvidenceError("Unexpected, substituted or missing web case files")
    quality = _decode_json(files["source-quality-and-scope.json"])
    if (quality.get("source_grade") != scout.SOURCE_GRADE
            or quality.get("verified_original_HTTP_byte_cases") != 0
            or quality.get("externally_adjudicated_human_labels") != 0
            or quality.get("captured_browser_text_cases") != len(expected)):
        raise EvidenceError("Source quality manifest claims an unsupported evidence grade")
    cases = quality.get("cases")
    if not isinstance(cases, list) or [case.get("event_id") for case in cases] != expected:
        raise EvidenceError("Quality audit case list diverges from deterministic sample")
    totals = Counter()
    for case in cases:
        eid = case["event_id"]
        raw = files[f"cases/{eid}.browser-extracted.geojson"]
        if not raw or len(raw) > MAX_COMCAT_BYTES:
            raise EvidenceError("Web case body missing or oversized")
        parsed = parse_comcat_archive(raw, official_query(eid),
                                      "NOT_RECORDED_FROM_HTTP_HEADERS", "web-text-replay")
        expected_values = {
            "source_url": official_query(eid),
            "browser_transcript_sha256": _digest(raw),
            "browser_transcript_byte_count": len(raw),
            "product_versions_nested_in_event": parsed["distinct_product_versions"],
            "same_product_revision_chains": parsed["genuine_version_chains"],
            "earlier_included_product_versions": parsed["superseded_product_versions"],
            "deleted_product_versions": parsed["deleted_product_versions"],
            "product_chains_total": parsed["distinct_product_chains"],
            "parser_truncated_visible_chains": parsed["chains_omitted"] > 0,
        }
        if parsed["event_id"] != eid or any(case.get(k) != v for k, v in expected_values.items()):
            raise EvidenceError("Web transcript case counts / identity differ from preserved source")
        totals.update({"nested_product_versions": parsed["distinct_product_versions"],
                       "same_product_revision_chains": parsed["genuine_version_chains"],
                       "earlier_included_product_versions": parsed["superseded_product_versions"],
                       "deleted_product_versions": parsed["deleted_product_versions"],
                       "event_bodies_with_revision_chain": int(parsed["genuine_version_chains"] > 0)})
    if quality.get("profile") != dict(totals):
        raise EvidenceError("Aggregate source structural audit does not replay")
    if files["OPEN_PHASE2_CORPUS.html"] != render_explorer(selection, quality):
        raise EvidenceError("Offline corpus explorer differs from validated package metadata")
    return {"selection": selection, "quality": quality,
            "package_transcript_sha256": _digest(path.read_bytes()),
            "package_source_grade": scout.SOURCE_GRADE}, files


def reconcile(package: Path, captures_dir: Path) -> dict:
    verified, files = verify_web_package(package)
    expected = [case["event_id"] for case in verified["quality"]["cases"]]
    receipts = {}
    if captures_dir.exists():
        for path in sorted(captures_dir.glob("*.receipt.json")):
            receipt = _decode_json(path.read_bytes())
            eid = receipt.get("event_id")
            if eid not in expected:
                raise EvidenceError("A direct receipt is not part of the fixed web-scout sample")
            if eid in receipts:
                raise EvidenceError("Multiple direct receipts for one event; resolve timepoint explicitly")
            receipts[eid] = receipt
    outcome = []
    totals = Counter()
    for eid in expected:
        web_bytes = files[f"cases/{eid}.browser-extracted.geojson"]
        web = _decode_json(web_bytes)
        if eid not in receipts:
            status = "NOT_RECAPTURED"
            outcome.append({"event_id": eid, "status": status, "web_transcript_sha256": _digest(web_bytes)})
            totals[status] += 1
            continue
        receipt = receipts[eid]
        name = receipt.get("raw_file")
        if (receipt.get("schema") != "rivraq-research-receipt-v1"
                or receipt.get("event_id") != eid
                or receipt.get("source_url") != official_query(eid)
                or receipt.get("request_comcat_query_mode") != "SUPERSEDED_AND_DELETED_PRODUCT_HISTORY"
                or type(receipt.get("http_status_observed")) is not int
                or receipt["http_status_observed"] != 200
                or receipt.get("http_method") != "GET"
                or receipt.get("redirect_followed") is not False
                or receipt.get("effective_url_observed") != official_query(eid)
                or receipt.get("publisher_signature_verified") is not False
                or not isinstance(receipt.get("http_response_headers_recorded"), dict)
                or not isinstance(name, str) or Path(name).name != name):
            raise EvidenceError("Direct source is missing strict HTTP 200, exact URL, no-redirect provenance for selected event")
        validate_local_utc_clock(receipt.get("acquired_at_utc"))
        raw = (captures_dir / name).read_bytes()
        if (not raw or len(raw) > MAX_COMCAT_BYTES
                or _digest(raw) != receipt.get("exact_raw_body_sha256")
                or len(raw) != receipt.get("exact_raw_body_bytes")):
            raise EvidenceError("Direct HTTP body and receipt integrity disagree")
        parsed = parse_comcat_archive(raw, official_query(eid),
                                      receipt["acquired_at_utc"], "http-receipt-replay")
        if parsed["event_id"] != eid or parsed["distinct_product_versions"] != receipt.get("nested_product_versions"):
            raise EvidenceError("Direct receipt's scientific source units do not replay")
        direct = _decode_json(raw)
        same_bytes = raw == web_bytes
        same_json = _canonical_json(direct) == _canonical_json(web)
        status = ("EXACT_STORED_BYTES_MATCH" if same_bytes else
                  "JSON_CONTENT_MATCH_ONLY" if same_json else "SOURCE_CONTENT_DIFFERENCE")
        web_products, direct_products = _product_index(web), _product_index(direct)
        both = web_products.keys() & direct_products.keys()
        comparison = {
            "web_product_versions": len(web_products), "direct_product_versions": len(direct_products),
            "product_identities_added": len(direct_products.keys() - web_products.keys()),
            "product_identities_missing": len(web_products.keys() - direct_products.keys()),
            "same_version_payload_differences": sum(web_products[k] != direct_products[k] for k in both),
            "event_summary_or_geometry_differs": _canonical_json({
                "properties": {k: v for k, v in web.get("properties", {}).items() if k != "products"},
                "geometry": web.get("geometry")}) != _canonical_json({
                "properties": {k: v for k, v in direct.get("properties", {}).items() if k != "products"},
                "geometry": direct.get("geometry")}),
        }
        outcome.append({"event_id": eid, "status": status,
                        "web_transcript_sha256": _digest(web_bytes),
                        "direct_original_http_sha256_local_receipt": _digest(raw),
                        "direct_capture_clock": receipt["acquired_at_utc"],
                        "direct_http_headers_recorded": receipt.get("http_response_headers_recorded", {}),
                        "comparison": comparison})
        totals[status] += 1
    return {
        "schema": "rivraq-phase2-web-to-direct-source-reconciliation-v1",
        "status": "LOCAL_RECONCILIATION_ONLY_NOT_PUBLISHER_AUTHENTICATED",
        "web_package_sha256": verified["package_transcript_sha256"],
        "web_source_grade": scout.SOURCE_GRADE,
        "event_clusters": len(expected), "counts": dict(totals),
        "direct_event_bodies_with_valid_local_receipts": len(expected) - totals["NOT_RECAPTURED"],
        "independent_human_adjudications": 0,
        "source_warning": "Direct captures compare to third-party web text, not to an independently timestamped upstream signature. Content differences may reflect a later USGS revision, not necessarily corruption; investigate before acceptance.",
        "events": outcome,
    }


def capture_fixed_sample(package: Path, captures_dir: Path, *, limit: int = 24,
                         delay_seconds: float = 1.5, capture_fn=capture_event,
                         pause_fn=time.sleep) -> dict:
    """One-command direct recapture; bounded requests, no event substitution.

    Existing receipts are left intact. Failures remain visible, not estimated.
    This command must run on a machine with actual direct USGS HTTPS access.
    """
    if type(limit) is not int or not 1 <= limit <= 24:
        raise EvidenceError("Direct recapture limit must be 1..24 events")
    if not 0 <= delay_seconds <= 30:
        raise EvidenceError("Direct recapture delay must be between 0 and 30 seconds")
    verified, _ = verify_web_package(package)
    selected = [item["event_id"] for item in verified["quality"]["cases"]][:limit]
    results = []
    for index, eid in enumerate(selected):
        if index and delay_seconds:
            pause_fn(delay_seconds)
        existing = list(captures_dir.glob(f"{eid}_*.receipt.json")) if captures_dir.exists() else []
        if len(existing) > 1:
            raise EvidenceError("Direct source has multiple receipts for one event; resolve before recapture")
        if existing:
            results.append({"event_id": eid, "status": "ALREADY_PRESENT_NOT_OVERWRITTEN"})
            continue
        try:
            acquired = capture_fn(eid, captures_dir)
            results.append({"event_id": eid, "status": "DIRECT_HTTP_CAPTURE_SAVED",
                            "body_sha256": acquired["receipt"]["exact_raw_body_sha256"]})
        except EvidenceError as exc:
            results.append({"event_id": eid, "status": "ACQUISITION_FAILED_NO_SUBSTITUTION",
                            "error": str(exc)[:200]})
    record = {"schema": "rivraq-phase2-direct-capture-attempt-v1",
              "source_package_sha256": verified["package_transcript_sha256"],
              "selected_events_attempted": len(selected),
              "statuses": dict(Counter(row["status"] for row in results)),
              "attempted": results, "no_source_publisher_signature_claim": True}
    captures_dir.mkdir(parents=True, exist_ok=True)
    with (captures_dir / "direct-attempts.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=scout.WORKSPACE / scout.ARCHIVE_NAME)
    parser.add_argument("--captures", type=Path, default=scout.PROJECT / ".rivraq-private" / "phase2-direct" / "captures")
    parser.add_argument("--output", type=Path, help="New JSON report path; never overwrites")
    parser.add_argument("--fetch-direct", action="store_true",
                        help="Opt-in live HTTPS recapture of the frozen selected IDs; no substitutes")
    parser.add_argument("--limit", type=int, default=24,
                        help="When --fetch-direct is used, request the first 1..24 fixed IDs")
    parser.add_argument("--delay-seconds", type=float, default=1.5,
                        help="Delay between USGS live API requests (default 1.5 seconds)")
    args = parser.parse_args()
    capture_status = (capture_fixed_sample(args.package, args.captures,
                                          limit=args.limit, delay_seconds=args.delay_seconds)
                      if args.fetch_direct else None)
    result = reconcile(args.package, args.captures)
    if capture_status is not None:
        result["capture_attempt"] = capture_status
    output = json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as destination:
            destination.write(output)
    print(output)


if __name__ == "__main__":
    main()
