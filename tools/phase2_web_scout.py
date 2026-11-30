"""Audit and package third-party *web-extracted* USGS JSON transcripts.

Do NOT confuse a browser-text transcript with exact original HTTP response
bytes. This supplementary dataset is held separately from RIVRAQ's signed
source-capture / Passport evidence pipeline and cannot confer USGS authenticity.
"""

from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import zipfile

from rivraq.comcat_revisions import MAX_COMCAT_BYTES, official_query, parse_comcat_archive
from rivraq.human_validation import development_event_ids
from rivraq.phase2_holdout import frame_url, make_selection
from rivraq.science import EvidenceError
from rivraq.tools.phase2_web_view import render as render_explorer


PROJECT = Path(__file__).resolve().parents[1]
WORKSPACE = PROJECT.parent
FRAME_START = "2026-11-15"
FRAME_END = "2026-11-22"
SEED = "RIVRAQ-PHASE2-DEC2026-v1"
TARGET = 24
SOURCE_GRADE = "THIRD_PARTY_BROWSER_EXTRACTED_JSON_TRANSCRIPT_NOT_ORIGINAL_HTTP_BYTES"
ARCHIVE_NAME = "RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip"
DOC = PROJECT / "docs" / "PHASE2_SOURCE_RECONCILIATION_V0.19.md"


def canonical(value: dict) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False,
                       separators=(",", ":")) + "\n").encode("utf-8")


def _archive(entries: list[tuple[str, bytes]], target: Path) -> dict:
    inventory = [{"path": path, "bytes": len(data),
                  "sha256": hashlib.sha256(data).hexdigest()}
                 for path, data in sorted(entries)]
    manifest = {"schema": "rivraq-browser-transcript-package-manifest-v1",
                "source_grade": SOURCE_GRADE, "files": inventory,
                "does_not_authenticate_upstream_publisher": True}
    entries.append(("PACKAGE_MANIFEST.json", canonical(manifest)))
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=8) as archive:
        for name, content in sorted(entries):
            info = zipfile.ZipInfo(name, (2026, 11, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED,
                             compresslevel=8)
    with zipfile.ZipFile(target) as archive:
        if archive.testzip() is not None:
            raise EvidenceError("Web transcript archive CRC failed")
        for entry in inventory:
            if hashlib.sha256(archive.read(entry["path"])).hexdigest() != entry["sha256"]:
                raise EvidenceError("Packaged browser-extracted source file digest mismatch")
    return {"file": str(target), "bytes": target.stat().st_size,
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "files": len(entries)}


def build(root: Path, output: Path | None = None) -> dict:
    frame_path = root / "official-frame.browser-extracted.geojson"
    if not frame_path.is_file() or not DOC.is_file():
        raise EvidenceError("Browser-transcript frame and scientific disclosure must both exist")
    frame_text = frame_path.read_bytes()
    selection = make_selection(frame_text, start=FRAME_START, end=FRAME_END,
                               source_url=frame_url(FRAME_START, FRAME_END),
                               max_events=TARGET, seed=SEED)
    expected = [item["event_id"] for item in selection["selected"]]
    if len(expected) != TARGET:
        raise EvidenceError("Observed web frame did not contain all preregistered 24 selection slots")
    if len(set(expected)) != len(expected):
        raise EvidenceError("Duplicate selected event ID")
    if set(expected) & development_event_ids():
        raise EvidenceError("Browser sample overlaps development-exposed events")
    observed_files = sorted((root / "cases").glob("*.browser-extracted.geojson"))
    if {path.name.removesuffix(".browser-extracted.geojson") for path in observed_files} != set(expected):
        raise EvidenceError("Missing, extra, or substituted event transcript in fixed selection")
    totals = Counter()
    entries: list[tuple[str, bytes]] = [
        ("selection-frame/USGS_BROWSER_TRANSCRIPT.geojson", frame_text),
        ("selection-frame/selection.json", canonical(selection)),
        ("README_AND_EVIDENCE_LIMITS.md", DOC.read_bytes()),
    ]
    cases = []
    for eid in expected:
        path = root / "cases" / (eid + ".browser-extracted.geojson")
        raw = path.read_bytes()
        if not raw or len(raw) > MAX_COMCAT_BYTES:
            raise EvidenceError("Missing or oversized web-transcript event record")
        report = parse_comcat_archive(raw, official_query(eid), "NOT_RECORDED_FROM_HTTP_HEADERS",
                                      "third-party-web-text-extraction")
        if report["event_id"] != eid:
            raise EvidenceError("Extracted source ID differs from originally selected event")
        if report["total_product_objects"] < report["distinct_product_versions"]:
            raise EvidenceError("Source product object counts incoherent")
        event = {"event_id": eid,
                 "source_url": official_query(eid),
                 "browser_transcript_sha256": hashlib.sha256(raw).hexdigest(),
                 "browser_transcript_byte_count": len(raw),
                 "product_versions_nested_in_event": report["distinct_product_versions"],
                 "same_product_revision_chains": report["genuine_version_chains"],
                 "earlier_included_product_versions": report["superseded_product_versions"],
                 "deleted_product_versions": report["deleted_product_versions"],
                 "product_chains_total": report["distinct_product_chains"],
                 "parser_truncated_visible_chains": report["chains_omitted"] > 0}
        cases.append(event)
        totals["nested_product_versions"] += report["distinct_product_versions"]
        totals["same_product_revision_chains"] += report["genuine_version_chains"]
        totals["earlier_included_product_versions"] += report["superseded_product_versions"]
        totals["deleted_product_versions"] += report["deleted_product_versions"]
        totals["event_bodies_with_revision_chain"] += int(report["genuine_version_chains"] > 0)
        entries.append((f"cases/{eid}.browser-extracted.geojson", raw))
    audit = {
        "schema": "rivraq-phase2-web-transcript-quality-v1",
        "observed_date": "2026-11-30",
        "source_grade": SOURCE_GRADE,
        "sampling_frame": {"source_url": frame_url(FRAME_START, FRAME_END),
                           "extracted_text_sha256": hashlib.sha256(frame_text).hexdigest(),
                           "original_web_features_observed": selection["frame"]["raw_feature_count"],
                           "eligible_new_events": selection["sample"]["eligible_event_clusters"],
                           "selected_events": len(expected),
                           "selected_by_stratum": selection["sample"]["selected_by_stratum"],
                           "selection_seed": SEED},
        "captured_browser_text_cases": len(cases),
        "verified_original_HTTP_byte_cases": 0,
        "externally_adjudicated_human_labels": 0,
        "development_event_overlap": 0,
        "profile": dict(totals),
        "unit_warning": "Product versions and history chains are nested within 24 event bodies; not independent event samples.",
        "transcript_warning": (
            "A third-party web extraction tool returned JSON text from official URLs. "
            "The exact original HTTP response octets, status/ETag headers and publisher signature "
            "were not preserved or independently verified. Hashes cover these exported transcripts only."),
        "independent_labels": "NOT COLLECTED",
        "engine_predictions": "NOT RUN ON HOLDOUT BEFORE REVIEW",
        "cases": cases,
    }
    entries.append(("source-quality-and-scope.json", canonical(audit)))
    entries.append(("OPEN_PHASE2_CORPUS.html", render_explorer(selection, audit)))
    target = output if output is not None else WORKSPACE / ARCHIVE_NAME
    package = _archive(entries, target)
    return {"quality": {key: value for key, value in audit.items() if key != "cases"},
            "package": package}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=PROJECT / ".rivraq-private" / "phase2-web")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    print(json.dumps(build(args.root, args.output), indent=2))
