"""Conservative interoperable PROV-O/JSON-LD receipt for *local* captures.

No verified upstream publishing agent or trusted timestamp is asserted. This
receipt is unsigned; use the separately signed capsule for offline integrity.
"""

from __future__ import annotations

from rivraq.science import Snapshot, report_for


def evidence_receipt(snapshots: list[Snapshot]) -> dict:
    report = report_for(snapshots)
    event_id = report["event_id"]
    nodes: list[dict] = []
    associations = []
    for i, view in enumerate(report["snapshots"], start=1):
        document = f"urn:rivraq:capture:{event_id}:{i}"
        capture = f"urn:rivraq:acquisition:{event_id}:{i}"
        nodes.append({
            "@id": document, "@type": "prov:Entity",
            "prov:wasGeneratedBy": {"@id": capture},
            "rivraq:sha256": view["raw_sha256"],
            "rivraq:byteCount": view["raw_byte_count"],
            "rivraq:sourceURLClaim": view["source_url"],
            "rivraq:sourceProvenance": view["provenance"],
            "rivraq:publisherUpdatedClaim": view["source_updated"],
        })
        nodes.append({
            "@id": capture, "@type": "prov:Activity",
            "prov:endedAtTime": view["captured_at"],
            "rivraq:captureClockNotCertified": True,
        })
        associations.append({"@id": document})
    nodes.append({
        "@id": f"urn:rivraq:analysis:{event_id}",
        "@type": "prov:Entity",
        "prov:wasDerivedFrom": associations,
        "rivraq:realRevisionAllowed": report["claim_admissibility"]["real_source_revision_observed"]["admissible"],
        "rivraq:relocationSignificanceAllowed": False,
        "rivraq:scientificChangeClassification": (report["scientific_core_v2"]["overall"] or {}).get("classification", "ONE_CAPTURE"),
        "rivraq:semanticSHA256": report["scientific_core_v2"]["semantic_sha256"][-1],
    })
    return {
        "@context": {"prov": "http://www.w3.org/ns/prov#", "rivraq": "urn:rivraq:vocabulary:"},
        "@graph": nodes,
        "receipt_kind": "local-source-to-claim-lineage",
        "event_id": event_id,
        "limits": [
            "This receipt is not signed; export a signed capsule to verify original bytes.",
            "Source URL and capture clock are local acquisition claims, not publisher-certified attestations.",
            "Neither source publication nor full historical publisher revisions are independently authenticated.",
        ],
    }
