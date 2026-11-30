"""Build a reproducible, publish-safe static demo from the five-body corpus.

It copies original archived bytes without rewriting them. The demo must not
represent itself as live data, a publisher-authenticated receipt or a human
validated scientific finding.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from rivraq.claim_passport import make_passport
from rivraq.claim_survival import replay_origin_assertions
from rivraq.evidence_criticality import inspect_critical_evidence
from rivraq.comcat_revisions import official_query, parse_comcat_archive
from rivraq.evidence_corpus import CAPTURE_CLOCKS, EVENTS, _pinned_bytes


OUTPUT = Path(__file__).resolve().parent
PRIORITY = ("origin", "shakemap", "losspager", "internal-moment-tensor", "moment-tensor")
# Preserve the historical demo's explicitly labelled model on every machine.
# The live workbench still chooses WGS84 whenever GeographicLib is installed.
COORDINATE_MODEL = "spherical"


def build(output: Path = OUTPUT) -> dict:
    destination = output / "data"
    destination.mkdir(parents=True, exist_ok=True)
    cases = []
    for event_id in EVENTS:
        raw = _pinned_bytes(event_id)
        url = official_query(event_id)
        report = parse_comcat_archive(raw, url, CAPTURE_CLOCKS[event_id], "official-curated",
                                      coordinate_model=COORDINATE_MODEL)
        chains = [chain for chain in report["chains"] if chain["genuine_product_version_chain"]]
        selection = []
        for category in PRIORITY:
            candidate = next((item for item in chains if item["type"] == category), None)
            if candidate and candidate not in selection:
                selection.append(candidate)
            if len(selection) == 3:
                break
        examples = []
        for chain in selection:
            last = chain["versions"][-1]
            passport = make_passport(raw, url, CAPTURE_CLOCKS[event_id], "official-curated",
                                     chain["source"], chain["type"], chain["code"],
                                     last["update_millis"], version=4)
            examples.append({
                "product_type": chain["type"], "source": chain["source"], "code": chain["code"],
                "versions_count": len(chain["versions"]),
                "last_update": last["update_time"],
                "prior_update": chain["versions"][-2]["update_time"],
                "status": last["status"],
                "transition": chain["adjacent_transitions"][-1],
                "claims": [{key: item[key] for key in ("id", "verdict", "title", "explanation",
                                                       "missing_prerequisites", "evidence_gap")}
                           for item in passport["claims"]],
                "contract": passport["scientific_contract_v4"],
                "legacy_contract_v3": passport["scientific_contract_v3"],
                "lineage_graph": passport["observed_product_lineage_graph"],
                "source_pointer": passport["observations"]["selected_product_pointer"],
                "assertion_replay": replay_origin_assertions(
                    report, source=chain["source"], product_type=chain["type"], code=chain["code"]),
                "criticality": inspect_critical_evidence(
                    raw, url, CAPTURE_CLOCKS[event_id], "official-curated", chain["source"],
                    chain["type"], chain["code"], last["update_millis"]),
            })
        raw_file = destination / (event_id + ".geojson")
        raw_file.write_bytes(raw)  # deterministic project-generated copy, no source reserialization
        cases.append({
            "event_id": event_id, "place": report["place"], "source_url": url,
            "raw_sha256": hashlib.sha256(raw).hexdigest(), "raw_bytes": len(raw),
            "capture_clock": CAPTURE_CLOCKS[event_id],
            "source_response_grain": "one original source HTTP body with nested product versions",
            "versions_in_source_body": report["distinct_product_versions"],
            "historical_chains": report["genuine_version_chains"],
            "raw_download": "data/" + raw_file.name,
            "examples": examples,
        })
    payload = {
        "schema": "rivraq-static-judge-demo-v2",
        "as_of": "2026-11-29",
        "data_status": "PINNED ARCHIVED REAL USGS RESPONSES — NOT LIVE, NOT PUBLISHER SIGNED",
        "independent_human_validation": "NOT CONDUCTED",
        "cases": cases,
        "scope": "Product versions in 3 saved event responses; not past full-event captures or a globally representative dataset",
    }
    serialized = (json.dumps(payload, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")) + "\n").encode("utf-8")
    (output / "data.json").write_bytes(serialized)
    return {"cases": len(cases), "chosen_product_lineages": sum(len(c["examples"]) for c in cases),
            "static_data_sha256": hashlib.sha256(serialized).hexdigest(),
            "raw_source_responses": len(cases), "data_bytes": len(serialized)}


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
