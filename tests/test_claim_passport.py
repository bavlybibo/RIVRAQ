"""Falsifiable gates, source pointers and independent offline passport replay."""

from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
import zipfile
from unittest.mock import patch

from fastapi.testclient import TestClient

from rivraq.app import app
from rivraq.capsule import local_public_if_exists
from rivraq.claim_passport import canonical, make_passport, make_signed_bundle, verify_signed_bundle
from rivraq.comcat_revisions import official_query, parse_comcat_archive
from rivraq.comcat_store import store_comcat
from rivraq.science import EvidenceError


DATA = Path(__file__).resolve().parents[1] / "data"
EVENT = "us6000ue3p"


def original() -> bytes:
    return (DATA / f"comcat_{EVENT}_superseded_2026-11-29.geojson").read_bytes()


def report() -> dict:
    return parse_comcat_archive(original(), official_query(EVENT), "2026-11-29T20:00:00Z", "official-curated")


def origin():
    return next(c for c in report()["chains"] if c["type"] == "origin" and c["source"] == "us")


def passport_for(chain=None, index=-1) -> dict:
    chain = chain or origin()
    return make_passport(original(), official_query(EVENT), "2026-11-29T20:00:00Z",
                         "official-curated", chain["source"], chain["type"], chain["code"],
                         chain["versions"][index]["update_millis"])


class ClaimPassportTests(unittest.TestCase):
    def setUp(self):
        self.private = tempfile.TemporaryDirectory()
        self.addCleanup(self.private.cleanup)
        env = patch.dict(os.environ, {"RIVRAQ_DATA_DIR": self.private.name})
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_origin_claims_bind_real_previous_product_and_source_json_pointers(self):
        result = passport_for()
        lookup = {claim["id"]: claim for claim in result["claims"]}
        self.assertEqual(result["schema"], "rivraq-claim-evidence-passport-v2")
        self.assertEqual(result["verdict_counts"]["SUPPORTED"], 4)
        self.assertEqual(result["verdict_counts"]["WITHHELD"], 4)
        for name in ("raw_body_integrity", "same_product_revision",
                     "tracked_property_revision", "origin_estimate_revision"):
            self.assertEqual(lookup[name]["verdict"], "SUPPORTED", name)
        for name in ("reconstructed_whole_event_history", "statistically_significant_relocation",
                     "upstream_publisher_authentication", "linked_product_contents_analysed"):
            self.assertEqual(lookup[name]["verdict"], "WITHHELD", name)
            self.assertTrue(lookup[name]["missing_prerequisites"])
        first = lookup["origin_estimate_revision"]["evidence"][0]
        self.assertEqual(first["source_sha256"], hashlib.sha256(original()).hexdigest())
        raw_source = json.loads(original())
        pointer = first["json_pointer"].split("/")[1:]
        value = raw_source
        for token in pointer:
            token = token.replace("~1", "/").replace("~0", "~")
            value = value[int(token)] if isinstance(value, list) else value[token]
        self.assertEqual(value["source"], "us")
        self.assertEqual(value["properties"]["depth"], "188.422")
        self.assertEqual(result["observations"]["reported_origin_estimate_field_changes"][0]["field"],"depth")
        graph=result["provenance_graph"]
        self.assertEqual(graph["@context"]["prov"],"http://www.w3.org/ns/prov#")
        self.assertEqual(len([x for x in graph["@graph"] if x["@type"]=="prov:Activity"]),1)
        self.assertEqual(len([x for x in graph["@graph"] if x["@type"]=="prov:Entity"]),11)

    def test_shakemap_product_scalar_change_does_not_become_origin_claim(self):
        shakemap = next(chain for chain in report()["chains"] if chain["type"] == "shakemap" and
                        chain["genuine_product_version_chain"])
        result=passport_for(shakemap)
        claims={c["id"]:c for c in result["claims"]}
        self.assertEqual(claims["same_product_revision"]["verdict"],"SUPPORTED")
        self.assertEqual(claims["origin_estimate_revision"]["verdict"],"NOT_APPLICABLE")
        self.assertFalse(result["observations"]["reported_origin_estimate_field_changes"])

    def test_first_included_version_is_not_claimed_as_older_revision(self):
        result=passport_for(index=0)
        claims={c["id"]:c for c in result["claims"]}
        self.assertEqual(claims["same_product_revision"]["verdict"],"INSUFFICIENT_EVIDENCE")
        self.assertEqual(claims["origin_estimate_revision"]["verdict"],"INSUFFICIENT_EVIDENCE")
        self.assertIsNone(result["subject"]["earlier_included_update_time"])

    def test_invalid_selection_and_cross_event_identity_rejected(self):
        for kwargs in (
            dict(source="wrong",product_type="origin",code="us6000ue3p",update_millis=origin()["versions"][-1]["update_millis"]),
            dict(source="us",product_type="origin",code="us6000ue3p",update_millis=12345),
        ):
            with self.assertRaises(EvidenceError):
                make_passport(original(),official_query(EVENT),"2026-11-29T20:00:00Z","official-curated",**kwargs)

    def test_signed_zip_verifies_recomputed_origin_claims_offline(self):
        p=passport_for()
        archive=make_signed_bundle(original(),p)
        verified=verify_signed_bundle(archive)
        self.assertEqual(verified["integrity"],"PASS")
        self.assertEqual(verified["claim_recomputation"],"PASS")
        self.assertEqual(verified["claims_checked"],8)
        self.assertFalse(verified["signer_trusted_by_local_anchor"])
        self.assertIn("NOT VERIFIED",verified["upstream_source_signature"])
        self.assertTrue(verify_signed_bundle(archive,local_public_if_exists())["signer_trusted_by_local_anchor"])

    def test_modified_original_byte_and_modified_claim_are_rejected(self):
        archive=make_signed_bundle(original(),passport_for())
        with zipfile.ZipFile(io.BytesIO(archive)) as source:
            contents={name:source.read(name) for name in source.namelist()}
        for target,altered in (
            ("source/comcat-original.geojson",contents["source/comcat-original.geojson"]+b" "),
            ("passport.json",contents["passport.json"].replace(b'"SUPPORTED"',b'"WITHHELD"',1)),
        ):
            swapped={**contents,target:altered}
            out=io.BytesIO()
            with zipfile.ZipFile(out,"w") as z:
                for name,value in swapped.items(): z.writestr(name,value)
            with self.subTest(member=target),self.assertRaises(EvidenceError):
                verify_signed_bundle(out.getvalue())

    def test_re_signed_arbitrary_claims_rejected_by_independent_recomputation(self):
        from rivraq.capsule import get_local_identity
        archive=make_signed_bundle(original(),passport_for())
        with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
            items={name:bundle.read(name) for name in bundle.namelist()}
        forged=json.loads(items["passport.json"])
        forged["claims"][3]["verdict"]="WITHHELD"
        items["passport.json"]=canonical(forged)
        manifest=json.loads(items["manifest.json"])
        manifest["passport_sha256"]=hashlib.sha256(items["passport.json"]).hexdigest()
        items["manifest.json"]=canonical(manifest)
        items["manifest.ed25519.sig"]=get_local_identity().sign(items["manifest.json"])
        out=io.BytesIO()
        with zipfile.ZipFile(out,"w") as z:
            for name,value in items.items():z.writestr(name,value)
        with self.assertRaisesRegex(EvidenceError,"do not recompute"):
            verify_signed_bundle(out.getvalue())

    def test_http_passport_json_zip_and_binary_post_verify(self):
        version=origin()["versions"][-1]
        query={"view":"curated","source":"us","product_type":"origin",
               "code":"us6000ue3p","update_millis":version["update_millis"]}
        response=self.client.get(f"/api/passport/{EVENT}",params=query)
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json()["verdict_counts"]["SUPPORTED"],4)
        bundle=self.client.get(f"/api/passport/bundle/{EVENT}",params=query)
        self.assertEqual(bundle.status_code,200)
        verified=self.client.post("/api/passport/verify",content=bundle.content)
        self.assertEqual(verified.status_code,200)
        self.assertTrue(verified.json()["signer_trusted_by_local_anchor"])
        self.assertEqual(verified.json()["claims_checked"],8)
        self.assertEqual(self.client.post("/api/passport/verify",content=b"not a zip").status_code,422)
        self.assertEqual(self.client.get(f"/api/passport/{EVENT}",params={**query,"view":"fake"}).status_code,422)
        self.assertEqual(self.client.get(f"/api/passport/{EVENT}",params={**query,"update_millis":1}).status_code,422)

    def test_curated_passport_remains_exact_after_new_capture(self):
        changed=json.loads(original())
        changed["properties"]["place"]="TEST-ONLY different source capture"
        store_comcat(json.dumps(changed).encode(), official_query(EVENT), "2026-11-29T22:05:00Z")
        query={"source":"us","product_type":"origin","code":"us6000ue3p",
               "update_millis":origin()["versions"][-1]["update_millis"]}
        pinned=self.client.get(f"/api/passport/{EVENT}",params={**query,"view":"curated"}).json()
        newer=self.client.get(f"/api/passport/{EVENT}",params={**query,"view":"latest"}).json()
        self.assertEqual(pinned["original_response"]["sha256"],hashlib.sha256(original()).hexdigest())
        self.assertNotEqual(pinned["original_response"]["sha256"],newer["original_response"]["sha256"])
