"""Replay one source-only evidence ZIP and profile its *event* and *product* grains.

Descriptive provenance/data quality only. Does not inspect, infer, create or
score human annotations, and never converts nested products to IID earthquakes.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path, PurePosixPath
import stat
from statistics import median
import zipfile

from rivraq.comcat_revisions import official_query, parse_comcat_archive
from rivraq.official_http import validate_local_utc_clock
from rivraq.science import EvidenceError
from rivraq.tools.phase2_reconcile import _canonical_json, _product_index


MAX_ARCHIVE_UNCOMPRESSED = 120_000_000


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _strict_json(raw: bytes) -> dict:
    try:
        decoded = json.loads(raw, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
    except (UnicodeError, ValueError) as exc:
        raise EvidenceError("Source quality archive contains invalid strict JSON") from exc
    if not isinstance(decoded, dict):
        raise EvidenceError("Source quality archive expected a JSON object")
    return decoded


def profile_archive(path: Path) -> dict:
    """Verify embedded bytes/receipts, then count descriptive quality units.

    This profile *must not* be used as heldout Claim Engine accuracy. A local
    receipt can be honestly verified against a retained body, but independently
    certified upstream identity and clock attestation remain unavailable.
    """
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        if (len(infos) > 128 or len({info.filename for info in infos}) != len(infos)
                or sum(info.file_size for info in infos) > MAX_ARCHIVE_UNCOMPRESSED):
            raise EvidenceError("Duplicate or unbounded source quality archive members")
        for item in infos:
            name = PurePosixPath(item.filename)
            mode = item.external_attr >> 16
            if (name.is_absolute() or ".." in name.parts or "\\" in item.filename
                    or item.is_dir() or stat.S_ISLNK(mode)
                    or stat.S_IFMT(mode) not in (0, stat.S_IFREG)):
                raise EvidenceError("Unsafe source quality archive path/type")
        files = {item.filename: archive.read(item) for item in infos}
    if "MANIFEST.json" not in files:
        raise EvidenceError("Source-only evidence manifest missing")
    manifest = _strict_json(files["MANIFEST.json"])
    if (manifest.get("schema") != "rivraq-source-only-reconciliation-archive-v1"
            or manifest.get("externally_adjudicated_human_labels") != 0
            or manifest.get("publisher_signature_verified") is not False
            or manifest.get("browser_transcripts_are_original_http_bytes") is not False):
        raise EvidenceError("Source-only archive makes unsupported human or publisher claims")
    inventory = manifest.get("files")
    if (not isinstance(inventory, list) or len(inventory) != len(files) - 1
            or {entry.get("path") for entry in inventory if isinstance(entry, dict)}
            != set(files) - {"MANIFEST.json"}):
        raise EvidenceError("Source-only archive inventory is incomplete")
    for entry in inventory:
        if (not isinstance(entry, dict) or type(entry.get("bytes")) is not int
                or entry["bytes"] != len(files[entry["path"]])
                or entry.get("sha256") != _sha(files[entry["path"]])):
            raise EvidenceError("Source-only archive content differs from saved SHA-256 inventory")

    comparison = _strict_json(files.get("reconciliation.json", b""))
    if (comparison.get("schema") != "rivraq-phase2-web-to-direct-source-reconciliation-v1"
            or comparison.get("independent_human_adjudications") != 0
            or comparison.get("status") != "LOCAL_RECONCILIATION_ONLY_NOT_PUBLISHER_AUTHENTICATED"
            or _sha(files["browser-transcripts-NOT-ORIGINAL-HTTP.zip"])
            != comparison.get("web_package_sha256")):
        raise EvidenceError("Embedded source reconciliation cannot be tied to the archived web corpus")
    cases = comparison.get("events")
    if (not isinstance(cases, list) or len(cases) != manifest.get("sample_event_clusters")
            or len(cases) != manifest.get("direct_original_http_bodies_with_local_receipts")):
        raise EvidenceError("Source-only archive and reconciliation event denominators disagree")
    event_ids = [case.get("event_id") for case in cases if isinstance(case, dict)]
    if len(event_ids) != len(cases) or len(event_ids) != len(set(event_ids)):
        raise EvidenceError("Duplicate or invalid event records in source quality archive")
    with zipfile.ZipFile(BytesIO(files["browser-transcripts-NOT-ORIGINAL-HTTP.zip"])) as older:
        web_transcripts = {f"cases/{eid}.browser-extracted.geojson":
                           older.read(f"cases/{eid}.browser-extracted.geojson") for eid in event_ids}

    by_type, magnitude_methods, origin_states, block_reasons = Counter(), Counter(), Counter(), Counter()
    values, lags_days, events_with_history, events_with_origin_revision = [], [], 0, 0
    counts, event_summary = Counter(), Counter()
    timestamps = []
    for case in cases:
        eid = case["event_id"]
        matching = [name for name in files if name.startswith(f"direct-captures/{eid}_")
                    and name.endswith(".receipt.json")]
        if len(matching) != 1:
            raise EvidenceError("Expected exactly one retained local receipt per event")
        receipt = _strict_json(files[matching[0]])
        name = receipt.get("raw_file")
        if (not isinstance(name, str) or Path(name).name != name
                or receipt.get("event_id") != eid
                or receipt.get("source_url") != official_query(eid)
                or receipt.get("effective_url_observed") != official_query(eid)
                or receipt.get("request_comcat_query_mode") != "SUPERSEDED_AND_DELETED_PRODUCT_HISTORY"
                or receipt.get("http_method") != "GET"
                or type(receipt.get("http_status_observed")) is not int
                or receipt["http_status_observed"] != 200
                or receipt.get("redirect_followed") is not False
                or receipt.get("publisher_signature_verified") is not False
                or not isinstance(receipt.get("http_response_headers_recorded"), dict)):
            raise EvidenceError("Source quality receipt lacks strict local acquisition metadata")
        validate_local_utc_clock(receipt.get("acquired_at_utc"))
        raw = files.get("direct-captures/" + name)
        if (raw is None or len(raw) != receipt.get("exact_raw_body_bytes")
                or _sha(raw) != receipt.get("exact_raw_body_sha256")
                or _sha(raw) != case.get("direct_original_http_sha256_local_receipt")):
            raise EvidenceError("Retained response SHA-256/size differs from source receipt and reconciliation")
        parsed = parse_comcat_archive(raw, official_query(eid), receipt["acquired_at_utc"], "local-direct-archive")
        if parsed["event_id"] != eid or parsed["distinct_product_versions"] != receipt.get("nested_product_versions"):
            raise EvidenceError("Raw ComCat structure differs from retained source receipt")
        web_bytes = web_transcripts[f"cases/{eid}.browser-extracted.geojson"]
        direct_obj, web_obj = _strict_json(raw), _strict_json(web_bytes)
        actual_status = ("EXACT_STORED_BYTES_MATCH" if raw == web_bytes else
                         "JSON_CONTENT_MATCH_ONLY" if _canonical_json(direct_obj) == _canonical_json(web_obj)
                         else "SOURCE_CONTENT_DIFFERENCE")
        if case.get("status") != actual_status or case.get("web_transcript_sha256") != _sha(web_bytes):
            raise EvidenceError("Source reconciliation reported an incorrect raw/JSON equality result")
        web_products, direct_products = _product_index(web_obj), _product_index(direct_obj)
        both = web_products.keys() & direct_products.keys()
        expected_comparison = {
            "web_product_versions": len(web_products),
            "direct_product_versions": len(direct_products),
            "product_identities_added": len(direct_products.keys() - web_products.keys()),
            "product_identities_missing": len(web_products.keys() - direct_products.keys()),
            "same_version_payload_differences": sum(web_products[key] != direct_products[key] for key in both),
            "event_summary_or_geometry_differs": _canonical_json({
                "properties": {k: v for k, v in web_obj.get("properties", {}).items() if k != "products"},
                "geometry": web_obj.get("geometry")}) != _canonical_json({
                "properties": {k: v for k, v in direct_obj.get("properties", {}).items() if k != "products"},
                "geometry": direct_obj.get("geometry")}),
        }
        if case.get("comparison") != expected_comparison:
            raise EvidenceError("Source quality profile disagrees with nested product reconciliation")
        counts["event_clusters"] += 1
        counts["product_versions"] += parsed["distinct_product_versions"]
        counts["product_chains"] += parsed["distinct_product_chains"]
        counts["revision_chains"] += parsed["genuine_version_chains"]
        counts["deleted_versions"] += parsed["deleted_product_versions"]
        counts["duplicate_version_objects"] += parsed["duplicate_version_objects"]
        counts["parser_omitted_chains"] += parsed["chains_omitted"]
        events_with_history += parsed["genuine_version_chains"] > 0
        origin_changed = False
        for chain in parsed["chains"]:
            by_type[chain["type"]] += len(chain["versions"])
            if chain["type"] != "origin":
                continue
            for version in chain["versions"]:
                counts["origin_versions_visible"] += 1
                for field in ("latitude", "longitude", "magnitude", "depth"):
                    origin_states[field + ":" + version["reported_field_states"][field]] += 1
            for step in chain["adjacent_transitions"]:
                counts["origin_adjacent_transitions"] += 1
                origin_changed = True
                counts["origin_transitions_with_qualified_field_change"] += bool(
                    step["reported_qualified_estimate_value_changes"])
                for field in step["reported_blocked_estimate_value_changes"]:
                    block_reasons[field["why_not_comparable"]] += 1
        events_with_origin_revision += origin_changed
        source_obj = _strict_json(raw)
        props = source_obj.get("properties")
        geom = source_obj.get("geometry")
        if not isinstance(props, dict):
            raise EvidenceError("Original source missing event properties object")
        magnitude = props.get("mag")
        if type(magnitude) in (int, float) and math.isfinite(magnitude):
            values.append(float(magnitude))
        else:
            event_summary["magnitude_missing_or_invalid"] += 1
        method = props.get("magType")
        magnitude_methods[str(method) if method is not None else "MISSING"] += 1
        coords = geom.get("coordinates") if isinstance(geom, dict) else None
        if (isinstance(coords, list) and len(coords) >= 2
                and all(type(n) in (int, float) and math.isfinite(n) for n in coords[:2])
                and -180 <= coords[0] <= 180 and -90 <= coords[1] <= 90):
            event_summary["valid_reported_lon_lat"] += 1
        else:
            event_summary["invalid_or_missing_reported_lon_lat"] += 1
        t = props.get("time")
        if type(t) is int and t >= 0:
            timestamps.append(t)
            capture = datetime.fromisoformat(receipt["acquired_at_utc"].replace("Z", "+00:00"))
            lags_days.append((capture.timestamp() - t / 1000) / 86_400)
        else:
            event_summary["invalid_or_missing_event_time"] += 1

    if counts["parser_omitted_chains"] == 0 and counts["product_versions"] != sum(by_type.values()):
        raise EvidenceError("Source profile product-version count failed independent visible-chain reconciliation")
    if dict(Counter(case.get("status") for case in cases)) != comparison.get("counts"):
        raise EvidenceError("Source reconciliation categories do not agree with event-level case inventory")
    total_direct_versions = sum(case.get("comparison", {}).get("direct_product_versions", 0)
                                for case in cases)
    if total_direct_versions != counts["product_versions"]:
        raise EvidenceError("Compared version denominator differs from retained original source")
    return {
        "schema": "rivraq-phase2-direct-source-quality-v1",
        "source_zip_sha256": _sha(path.read_bytes()),
        "source_grade": "LOCAL_DIRECT_HTTP_BODY_AND_RECEIPT_NO_USGS_SIGNATURE",
        "population_scope": "Fixed November 2026 24-event reconnaissance, NOT future December prospective study",
        "sampling_units": {"independent_event_cluster_candidates": counts["event_clusters"],
                           "events_with_any_included_product_history": events_with_history,
                           "events_with_included_origin_product_revision": events_with_origin_revision},
        "nested_correlated_units": {key: counts[key] for key in
                                    ("product_versions", "product_chains", "revision_chains",
                                     "deleted_versions", "duplicate_version_objects",
                                     "parser_omitted_chains", "origin_versions_visible",
                                     "origin_adjacent_transitions",
                                     "origin_transitions_with_qualified_field_change")},
        "reported_event_summary_quality": {
            **dict(event_summary), "magnitude_type_frequency": dict(sorted(magnitude_methods.items())),
            "reported_magnitude_observed_range": [min(values), max(values)] if values else None,
            "event_time_utc_range": [datetime.fromtimestamp(min(timestamps) / 1000, timezone.utc).isoformat(),
                                     datetime.fromtimestamp(max(timestamps) / 1000, timezone.utc).isoformat()]
            if timestamps else None,
            "event_to_local_capture_lag_days_min_median_max": [round(min(lags_days), 2),
                                                                round(median(lags_days), 2),
                                                                round(max(lags_days), 2)] if lags_days else None,
        },
        "nested_source_product_type_counts": dict(sorted(by_type.items())),
        "visible_origin_field_states": dict(sorted(origin_states.items())),
        "origin_transition_blocked_change_reasons": dict(sorted(block_reasons.items())),
        "reconciliation_counts": comparison.get("counts"),
        "limits": [
            "Product versions/changes are correlated within earthquake events; not additional sample size.",
            "Revision comparisons describe included product objects, not past full-event pages.",
            "Each retained HTTP body is locally hashed; upstream publisher signature and clock attestation are not established.",
            "This source profile has no external human labels, Claim Engine accuracy or population generalization.",
            "Displayed origin chains may be capped; count chains_omitted before interpreting field coverage.",
        ],
        "independently_adjudicated_human_events": 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.dumps(profile_archive(args.archive), indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as dest:
            dest.write(report)
    print(report)


if __name__ == "__main__":
    main()
