"""Reproducible, bounded *new* ComCat captures with preserved acquisition context.

Research protocol: the output is one raw response body plus a separate local
receipt. This is a new *local capture*, not upstream signed authentication and
not a full historical event time series. Do not turn captured product objects
into independent fetches or statistical observations.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from rivraq.comcat_revisions import MAX_COMCAT_BYTES, official_query, parse_comcat_archive
from rivraq.official_http import fetch_exact_json, validate_local_utc_clock
from rivraq.science import EvidenceError


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def capture_event(event_id: str, output_dir: Path, *, opener=None,
                  acquired_at: str | None = None, include_deleted: bool = False) -> dict:
    """Fetch only the canonical official event URL. Never synthesize success."""
    url = official_query(event_id, include_deleted=include_deleted)
    body, transport = fetch_exact_json(url, timeout=15, max_bytes=MAX_COMCAT_BYTES,
                                       user_agent="RIVRAQ-research/0.22 (local provenance capture)",
                                       opener=opener)
    status, headers = transport["status"], transport["headers"]
    stamp = validate_local_utc_clock(acquired_at or _utc_now())
    parsed = parse_comcat_archive(body, url, stamp, "official-api")
    digest = hashlib.sha256(body).hexdigest()
    output_dir.mkdir(parents=True, exist_ok=True)
    # The URL flags define source capture scope. Even identical response bytes
    # must not merge receipts from two different query configurations.
    stem = f"{event_id}{'_with_deleted' if include_deleted else ''}_{digest[:20]}"
    raw_path, receipt_path = output_dir / f"{stem}.geojson", output_dir / f"{stem}.receipt.json"
    was_present_before = raw_path.exists()
    # Immutable content-addressed filenames. A duplicate re-fetch is verified
    # against existing bytes rather than destructively overwriting a capture.
    if raw_path.exists() and raw_path.read_bytes() != body:
        raise EvidenceError("Existing content-addressed filename conflicts with acquired bytes")
    if not raw_path.exists():
        try:
            with raw_path.open("xb") as fh:
                fh.write(body)
        except FileExistsError as exc:
            raise EvidenceError("Concurrent capture already claimed this content-addressed path") from exc
    receipt = {
        "schema": "rivraq-research-receipt-v1",
        "event_id": event_id,
        "source_url": url,
        "acquired_at_utc": stamp,
        "clock_basis": "local UTC clock at response handling; not externally timestamp-attested",
        "http_status_observed": status,
        "http_method": "GET",
        "redirect_followed": transport["redirect_followed"],
        "effective_url_observed": transport["effective_url"],
        "request_included_deleted": include_deleted,
        "request_comcat_query_mode": (
            "DELETED_EVENTS_AND_PRODUCTS_NO_SUPERSEDED_HISTORY" if include_deleted
            else "SUPERSEDED_AND_DELETED_PRODUCT_HISTORY"),
        "http_response_headers_recorded": headers,
        "exact_raw_body_sha256": digest,
        "exact_raw_body_bytes": len(body),
        "grain": "one captured HTTP response containing nested ComCat product versions",
        "nested_product_versions": parsed["distinct_product_versions"],
        "nested_product_chains": parsed["distinct_product_chains"],
        "multiple_version_chains": parsed["genuine_version_chains"],
        "deleted_product_versions": parsed["deleted_product_versions"],
        "publisher_signature_verified": False,
        "external_authenticity_statement": "NOT ESTABLISHED: HTTPS origin and locally recorded headers do not prove publisher signing",
        "raw_file": raw_path.name,
    }
    # Do not mutate a pre-existing receipt: two captures of identical bytes
    # can have different local acquisition clocks and headers; those are not
    # new raw source bodies. Preserve subsequent observations separately in
    # future longitudinal work, never overwrite their historical receipt.
    if not receipt_path.exists():
        with receipt_path.open("x", encoding="utf-8") as fh:
            json.dump(receipt, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
    else:
        retained = json.loads(receipt_path.read_text(encoding="utf-8"))
        if retained.get("exact_raw_body_sha256") != digest:
            raise EvidenceError("Existing receipt does not match immutable source bytes")
        receipt = retained
    return {"receipt": receipt, "raw_path": str(raw_path), "receipt_path": str(receipt_path),
            "identical_response_already_saved": was_present_before,
            "note": "The receipt proves a local capture record only; no source signing or sampling independence."}


def profile_receipts(folder: Path) -> dict:
    """Receipt-grain counters, not an inference over independent event versions."""
    captures = []
    by_event = Counter()
    hashes = set()
    strict_http = 0
    for receipt_path in sorted(folder.glob("*.receipt.json")):
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        if not isinstance(receipt.get("raw_file"), str) or Path(receipt["raw_file"]).name != receipt["raw_file"]:
            raise EvidenceError("Research receipt has an unsafe raw filename")
        raw_path = folder / receipt["raw_file"]
        raw = raw_path.read_bytes()
        if (hashlib.sha256(raw).hexdigest() != receipt["exact_raw_body_sha256"]
                or len(raw) != receipt["exact_raw_body_bytes"]):
            raise EvidenceError(f"Source bytes differ from receipt {receipt_path.name}")
        parsed = parse_comcat_archive(raw, receipt["source_url"], receipt["acquired_at_utc"], "official-api")
        if (parsed["event_id"] != receipt["event_id"]
                or parsed["distinct_product_versions"] != receipt["nested_product_versions"]):
            raise EvidenceError(f"Research receipt event or nested count does not reconcile: {receipt_path.name}")
        captures.append(receipt)
        by_event[receipt["event_id"]] += 1
        hashes.add(receipt["exact_raw_body_sha256"])
        strict_http += (type(receipt.get("http_status_observed")) is int
                        and receipt["http_status_observed"] == 200
                        and receipt.get("http_method") == "GET"
                        and receipt.get("redirect_followed") is False
                        and receipt.get("effective_url_observed") == receipt["source_url"])
    return {"schema": "rivraq-research-capture-profile-v1",
            "response_bodies": len(captures), "distinct_raw_sha256": len(hashes),
            "strict_http_200_exact_url_receipts": strict_http,
            "older_or_uncertain_http_receipts": len(captures) - strict_http,
            "distinct_events": len(by_event), "by_event_capture_count": dict(by_event),
            "nested_product_versions": sum(item["nested_product_versions"] for item in captures),
            "note": "Product versions are nested in source bodies; this is not a representative event sample. Legacy receipts missing HTTP status/redirect evidence are counted separately and not promoted to strict provenance."}


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture exact USGS product history for explicit event IDs")
    parser.add_argument("event_id", nargs="+", help="Canonical ComCat event identifier; user-chosen")
    parser.add_argument("--output-dir", type=Path, default=Path(".rivraq-private/research-captures"))
    parser.add_argument("--include-deleted", action="store_true",
                        help="Alternate event query includes deleted events/products, but does NOT include superseded product history; official API forbids combining both flags")
    args = parser.parse_args()
    results = [capture_event(event_id, args.output_dir, include_deleted=args.include_deleted)
               for event_id in args.event_id]
    print(json.dumps({"captured": results, "profile": profile_receipts(args.output_dir)},
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
