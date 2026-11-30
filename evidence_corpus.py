"""Pinned, mixed-grain source ledger and independently authored claim reference.

The reference labels are CURATOR labels, frozen outside the claim engine. This
module independently walks original JSON products to reject stale annotations;
it never uses Claim Engine outputs to construct a reference label.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

from rivraq.claim_passport import make_passport
from rivraq.comcat_revisions import official_query, parse_comcat_archive
from rivraq.science import EvidenceError


DATA = Path(__file__).resolve().parent / "data"
FROZEN_SHA256 = {
    "us6000ue97": "0f8e737d22f3669ec2903e57b5e74c555fe03e04b36cd7a3ed19364b17f6f046",
    "4p5_week": "b175d99a7d540223423fe4cdf7cfad0550a4cb4b0717cea1ebff3957a00da30b",
    "us6000ue3p": "766eee06965a9280067ab64029037ad94747f16a106ed40712b1196cdfe402e5",
    "us6000ucvm": "6657165fc27286c45f49b22154c43bcd0e687e8ab39c38591b780e73b64a43ab",
    "us6000ud6h": "2aa455513c3c9556fe2bae36e39dbac12b4c1b15743ae27244e954f28a972aea",
}
EVENTS = ("us6000ue3p", "us6000ucvm", "us6000ud6h")
FIELD_SET = (
    "magnitude", "magnitude-type", "magnitudeType", "latitude", "longitude",
    "depth", "depth-km", "evaluation-status", "evaluationStatus",
    "eventtime", "eventsource", "eventsourcecode", "origin-time",
    "review-status", "version", "maxmmi",
)
ORIGIN_FIELDS = {"latitude", "longitude", "depth", "magnitude", "magnitude-type", "eventtime"}
CAPTURE_CLOCKS = {"us6000ue3p": "2026-11-29T19:28:42Z",
                  "us6000ucvm": "2026-11-29T19:28:42Z",
                  "us6000ud6h": "2026-11-29T19:28:43Z",
                  "us6000ue97": "2026-11-29T17:20:25Z",
                  "4p5_week": "2026-11-29T17:20:10Z"}


def _source_path(key: str) -> Path:
    if key in EVENTS:
        return DATA / f"comcat_{key}_superseded_2026-11-29.geojson"
    if key == "us6000ue97":
        return DATA / "usgs_event_us6000ue97_2026-11-29.geojson"
    if key == "4p5_week":
        return DATA / "usgs_4p5_week_capture_2026-11-29.json"
    raise EvidenceError("Unknown pinned source key")


def _pinned_bytes(key: str) -> bytes:
    raw = _source_path(key).read_bytes()
    if hashlib.sha256(raw).hexdigest() != FROZEN_SHA256[key]:
        raise EvidenceError(f"Archived source {key} differs from its frozen raw SHA-256")
    return raw


def corpus_inventory() -> dict:
    """Do not conflate a feed row, product version, and source response."""
    sources = []
    totals = Counter()
    for key in (*EVENTS, "us6000ue97", "4p5_week"):
        raw = _pinned_bytes(key)
        is_product = key in EVENTS
        url = (official_query(key) if is_product else
               "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us6000ue97"
               if key == "us6000ue97" else
               "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson")
        item = {"source_key": key, "source_url": url,
                "raw_sha256": FROZEN_SHA256[key], "byte_count": len(raw),
                "captured_at_utc_from_original_local_file": CAPTURE_CLOCKS[key],
                "capture_clock_type": "local filesystem write time; not publisher certified",
                "http_headers_preserved": False, "publisher_signature_verified": False,
                "source_response_count": 1, "grain": ("product versions in one ComCat response" if is_product
                                                      else "one event view" if key == "us6000ue97"
                                                      else "one rolling-week summary feed")}
        if is_product:
            parsed = parse_comcat_archive(raw, url, CAPTURE_CLOCKS[key], "official-curated")
            item["product_versions"] = parsed["distinct_product_versions"]
            item["product_chains"] = parsed["distinct_product_chains"]
            item["revision_chains"] = parsed["genuine_version_chains"]
            item["earlier_included_product_versions"] = parsed["superseded_product_versions"]
            totals.update({"product_versions": parsed["distinct_product_versions"],
                           "product_chains": parsed["distinct_product_chains"],
                           "revision_chains": parsed["genuine_version_chains"],
                           "earlier_included_product_versions": parsed["superseded_product_versions"]})
        elif key == "4p5_week":
            feed = json.loads(raw)
            if feed.get("type") != "FeatureCollection" or not isinstance(feed.get("features"), list):
                raise EvidenceError("Archived feed does not have the expected summary format")
            item["summary_features"] = len(feed["features"])
            totals["summary_features"] = len(feed["features"])
        sources.append(item)
    return {"schema": "rivraq-source-corpus-ledger-v2", "pinned_source_responses": len(sources),
            "source_system": "USGS FDSN event API and USGS 4.5+ rolling-week feed",
            "as_of": "2026-11-29", "provenance_scope": "actual archived bytes with SHA-256; original HTTP headers not retained",
            "units": dict(totals), "sources": sources,
            "known_bias": "Purposive three-event ComCat selection; one rolling-week feed; not a representative benchmark of all earthquakes.",
            "note": "71 product versions and 86 feed rows are nested within just five pinned response bodies, not independent source captures."}


def _at_pointer(obj: dict, pointer: str) -> dict:
    if not isinstance(pointer, str) or not pointer.startswith("/properties/products/"):
        raise EvidenceError("Reference points outside the preserved ComCat product tree")
    node = obj
    try:
        for token in pointer.split("/")[1:]:
            token = token.replace("~1", "/").replace("~0", "~")
            node = node[int(token)] if isinstance(node, list) else node[token]
    except (KeyError, IndexError, ValueError, TypeError) as exc:
        raise EvidenceError("Frozen reference JSON Pointer does not resolve") from exc
    if not isinstance(node, dict):
        raise EvidenceError("Frozen reference pointer does not name a product object")
    return node


def _reference_expected(c: dict, original: dict, order: list[str], labels: dict[str, str]) -> dict:
    """Independently check a hand-labeled reference against raw JSON itself."""
    selected = _at_pointer(original, c["pointer"])
    if (selected.get("source"), selected.get("code"), selected.get("updateTime")) != (
            c["source"], c["code"], c["update_millis"]):
        raise EvidenceError(f"Reference {c['id']} product identity or update differs from raw source")
    if c["pointer"].split("/")[3] != c["type"]:
        raise EvidenceError(f"Reference {c['id']} product type differs")
    actual = [x for x in original["properties"]["products"][c["type"]]
              if x.get("source") == c["source"] and x.get("code") == c["code"]
              and isinstance(x.get("updateTime"), int) and not isinstance(x.get("updateTime"), bool)
              and x["updateTime"] < c["update_millis"]]
    closest = max(actual, key=lambda x: x["updateTime"]) if actual else None
    before = _at_pointer(original, c["prior_pointer"]) if c["prior_pointer"] is not None else None
    if before != closest:
        raise EvidenceError(f"Reference {c['id']} earlier-product pointer is not adjacent")
    older = (before or {}).get("properties") or {}
    newer = selected.get("properties") or {}
    changed = before is not None and any(
        (str(older.get(k)) if older.get(k) is not None else None) !=
        (str(newer.get(k)) if newer.get(k) is not None else None)
        for k in FIELD_SET if k in older or k in newer)
    origin_changed = before is not None and any(
        (str(older.get(k)) if older.get(k) is not None else None) !=
        (str(newer.get(k)) if newer.get(k) is not None else None)
        for k in ORIGIN_FIELDS if k in older or k in newer)
    independent = {
        "raw_body_integrity": "SUPPORTED", "same_product_revision": "SUPPORTED" if before else "INSUFFICIENT_EVIDENCE",
        "tracked_property_revision": ("SUPPORTED" if changed else "NOT_OBSERVED") if before else "INSUFFICIENT_EVIDENCE",
        "origin_estimate_revision": ("SUPPORTED" if origin_changed else "NOT_OBSERVED")
            if c["type"] == "origin" and before else
            "INSUFFICIENT_EVIDENCE" if c["type"] == "origin" else "NOT_APPLICABLE",
        "reconstructed_whole_event_history": "WITHHELD",
        "statistically_significant_relocation": "WITHHELD",
        "upstream_publisher_authentication": "WITHHELD",
        "linked_product_contents_analysed": "WITHHELD",
    }
    frozen = {k: labels[letter] for k, letter in zip(order, c["labels"])}
    if frozen != independent:
        raise EvidenceError(f"Frozen curator reference {c['id']} disagrees with raw JSON field inspection")
    return frozen


def evaluate_reference() -> dict:
    """A descriptive agreement check, explicitly NOT external accuracy proof."""
    reference = json.loads((DATA / "claim_reference_v2.json").read_text(encoding="utf-8"))
    order = reference["claim_order"]
    codes = reference["label_codes"]
    cases = reference["cases"]
    if len(order) != 8 or len(set(order)) != len(order):
        raise EvidenceError("Expected exactly eight distinct frozen reference claim identifiers")
    counts = Counter()
    confusions = defaultdict(Counter)
    rows = []
    seen = set()
    for c in cases:
        if c["id"] in seen or len(c["labels"]) != len(order):
            raise EvidenceError("Duplicate or malformed frozen reference case")
        seen.add(c["id"])
        if c["event_id"] not in EVENTS:
            raise EvidenceError("Reference case requires a pinned ComCat source")
        raw = _pinned_bytes(c["event_id"])
        expected = _reference_expected(c, json.loads(raw), order, codes)
        result = make_passport(raw, official_query(c["event_id"]), CAPTURE_CLOCKS[c["event_id"]],
                               "official-curated", c["source"], c["type"], c["code"], c["update_millis"])
        observed = {claim["id"]: claim["verdict"] for claim in result["claims"]}
        if set(observed) != set(expected):
            raise EvidenceError("Unexpected change to Claim Engine claim identifiers")
        mismatches = []
        for name in order:
            truth, pred = expected[name], observed[name]
            counts["judgments"] += 1
            counts["errors"] += truth != pred
            counts["supported_false_positives"] += pred == "SUPPORTED" and truth != "SUPPORTED"
            counts["supported_false_negatives"] += pred != "SUPPORTED" and truth == "SUPPORTED"
            confusions[truth][pred] += 1
            if truth != pred:
                mismatches.append({"claim": name, "reference": truth, "engine": pred})
        rows.append({"case_id": c["id"], "event_id": c["event_id"], "product_type": c["type"],
                     "product_source": c["source"], "source_json_pointer": c["pointer"],
                     "error_count": len(mismatches), "mismatches": mismatches})
    n = counts["judgments"]
    truth_supported = sum(confusions["SUPPORTED"].values())
    output = {"schema": "rivraq-frozen-reference-evaluation-v2", "evaluation_scope": reference["review_class"],
              "label_method": reference["annotation_method"], "limit": reference["limitations"],
              "cases": len(cases), "distinct_source_responses": len({x["event_id"] for x in cases}),
              "claim_judgments": n, "mismatched_verdicts": counts["errors"],
              "descriptive_disagreement_rate": (counts["errors"] / n if n else None),
              "supported_false_positives": counts["supported_false_positives"],
              "supported_false_negatives": counts["supported_false_negatives"],
              "supported_reference_count": truth_supported,
              "confusion_counts": {truth: dict(preds) for truth, preds in confusions.items()},
              "case_results": rows}
    return output
