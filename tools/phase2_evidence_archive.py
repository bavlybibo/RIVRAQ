"""Export a self-contained, source-only November reconnaissance audit archive.

No human labels, private research folders, signing keys, or external accuracy
claims are ever included. This package is a local evidence handoff, not a
publisher-authenticated scientific dataset or the December prospective holdout.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import zipfile

from rivraq.science import EvidenceError
from rivraq.tools.phase2_reconcile import reconcile, verify_web_package


def _json(data: dict) -> bytes:
    return (json.dumps(data, sort_keys=True, ensure_ascii=False,
                       allow_nan=False, separators=(",", ":")) + "\n").encode("utf-8")


README = """# RIVRAQ — November 2026 source-only reconciliation evidence

This evidence archive is NOT a December prospective holdout, independent
scientific accuracy validation, or proof of an upstream USGS signature.

`browser-transcripts-NOT-ORIGINAL-HTTP.zip` is the immutable earlier web-text
corpus. Original direct HTTP response bytes and locally recorded acquisition
receipts are in `direct-captures/`. `reconciliation.json` separates byte-level
equality, decoded JSON equality and product-version identity comparisons.

The `MANIFEST.json` contains a SHA-256 digest for each included file. Check it
and then replay the original reconciliation with the project source code.
The private attempt logs, any review identities, passwords and signing keys
are NOT included. Local HTTPS receipt metadata does not independently prove
USGS issued a digital signature or that local clocks are externally trusted.
""".encode("utf-8")


def build(web_package: Path, captures_dir: Path, output: Path) -> dict:
    verified, _ = verify_web_package(web_package)
    result = reconcile(web_package, captures_dir)
    expected = [case["event_id"] for case in verified["quality"]["cases"]]
    if result["direct_event_bodies_with_valid_local_receipts"] != len(expected):
        raise EvidenceError("Cannot publish an evidence-complete archive with missing direct responses")
    if result["independent_human_adjudications"] != 0:
        raise EvidenceError("This source-only export must never embed human-review labels")
    entries = [
        ("README.md", README),
        ("browser-transcripts-NOT-ORIGINAL-HTTP.zip", web_package.read_bytes()),
        ("reconciliation.json", _json(result)),
    ]
    for eid in expected:
        matches = sorted(captures_dir.glob(f"{eid}_*.receipt.json"))
        if len(matches) != 1 or matches[0].is_symlink():
            raise EvidenceError("Expected one safe verified direct receipt per frozen event")
        receipt_path = matches[0]
        receipt = json.loads(receipt_path.read_bytes())
        raw_path = captures_dir / receipt["raw_file"]
        if raw_path.is_symlink() or not raw_path.is_file():
            raise EvidenceError("Source-only archive contains a missing/unsafe original source body")
        entries.append(("direct-captures/" + receipt_path.name, receipt_path.read_bytes()))
        entries.append(("direct-captures/" + raw_path.name, raw_path.read_bytes()))
    inventory = [{"path": name, "bytes": len(body),
                  "sha256": hashlib.sha256(body).hexdigest()}
                 for name, body in sorted(entries)]
    manifest = {"schema": "rivraq-source-only-reconciliation-archive-v1",
                "sample_event_clusters": len(expected),
                "direct_original_http_bodies_with_local_receipts": len(expected),
                "externally_adjudicated_human_labels": 0,
                "publisher_signature_verified": False,
                "browser_transcripts_are_original_http_bytes": False,
                "files": inventory}
    entries.append(("MANIFEST.json", _json(manifest)))
    if output.exists():
        raise EvidenceError("Evidence archive already exists; never overwrite a saved scientific release")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as file, zipfile.ZipFile(file, "w", compression=zipfile.ZIP_DEFLATED,
                                                     compresslevel=8) as archive:
        for name, body in sorted(entries):
            entry = zipfile.ZipInfo(name, (2026, 11, 30, 0, 0, 0))
            entry.external_attr = 0o644 << 16
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, body, compress_type=zipfile.ZIP_DEFLATED,
                             compresslevel=8)
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise EvidenceError("Export ZIP CRC failed")
        for item in inventory:
            if (len(archive.read(item["path"])) != item["bytes"]
                    or hashlib.sha256(archive.read(item["path"])).hexdigest() != item["sha256"]):
                raise EvidenceError("Export manifest digest failed verification")
    return {"file": str(output), "bytes": output.stat().st_size,
            "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            "event_clusters": len(expected), "included_files": len(entries),
            "independent_human_labels": 0,
            "source_grade": "LOCALLY_RECORDED_OFFICIAL_HTTPS_NOT_PUBLISHER_SIGNED"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True,
                        help="Already verified browser transcript ZIP (NOT original HTTP)")
    parser.add_argument("--captures", type=Path, required=True,
                        help="Saved exact HTTP response bytes and local receipts")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.package, args.captures, args.output), indent=2))


if __name__ == "__main__":
    main()
