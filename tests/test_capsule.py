from __future__ import annotations

import io
import os
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from rivraq.capsule import _canonical_manifest, build_capsule, get_local_identity, local_key_path, public_pem, verify_capsule
from rivraq.science import EvidenceError, make_fixture


def altered_archive(original: bytes, filename: str, replacement: bytes) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(original)) as incoming, zipfile.ZipFile(buffer, "w") as outgoing:
        for name in incoming.namelist():
            outgoing.writestr(name, replacement if name == filename else incoming.read(name))
    return buffer.getvalue()


class EvidenceCapsuleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = patch.dict(os.environ, {"RIVRAQ_DATA_DIR": self.tmp.name})
        env.start()
        self.addCleanup(env.stop)
        self.sample = build_capsule(make_fixture())

    def test_public_key_is_pinned_locally_and_signature_passes(self):
        local_public = public_pem(get_local_identity())
        verified = verify_capsule(self.sample, trusted_public_pem=local_public)
        self.assertEqual(verified["integrity"], "PASS")
        self.assertTrue(verified["signer_trusted_by_local_anchor"])
        self.assertEqual(verified["snapshots"], 2)
        self.assertIn("NOT VERIFIED", verified["upstream_source_signature"])

    def test_self_signed_package_without_anchor_is_not_trusted(self):
        verified = verify_capsule(self.sample)
        self.assertEqual(verified["integrity"], "PASS")
        self.assertFalse(verified["signer_trusted_by_local_anchor"])

    def test_private_key_is_not_inside_capsule(self):
        with zipfile.ZipFile(io.BytesIO(self.sample)) as archive:
            members = archive.namelist()
        self.assertFalse(any("private" in name or "identity_ed25519.pem" in name for name in members))
        self.assertTrue(local_key_path().is_file())

    def test_identity_persists_between_issuances(self):
        first = public_pem(get_local_identity())
        build_capsule(make_fixture())
        self.assertEqual(first, public_pem(get_local_identity()))

    def test_modified_raw_snapshot_rejected(self):
        altered = altered_archive(self.sample, "snapshots/01.geojson", b'{"type":"Feature","id":"attack"}')
        with self.assertRaisesRegex(EvidenceError, "Snapshot integrity"):
            verify_capsule(altered)

    def test_signed_v2_addendum_verifies_and_tampering_rejects(self):
        self.assertTrue(verify_capsule(self.sample)["scientific_core_v2_verified"])
        self.assertTrue(verify_capsule(self.sample)["scientific_core_v3_verified"])
        with zipfile.ZipFile(io.BytesIO(self.sample)) as archive:
            manifest = json.loads(archive.read("manifest.json"))
        self.assertIn("semantic_sha256", manifest["scientific_core_v2"])
        manifest["scientific_core_v2"]["semantic_sha256"][0] = "f" * 64
        rebuilt = altered_archive(self.sample, "manifest.json", _canonical_manifest(manifest))
        with self.assertRaisesRegex(EvidenceError, "signature"):
            verify_capsule(rebuilt)

    def test_existing_v1_without_v2_addendum_remains_verifiable(self):
        with zipfile.ZipFile(io.BytesIO(self.sample)) as archive:
            original = {name: archive.read(name) for name in archive.namelist()}
        manifest = json.loads(original["manifest.json"])
        manifest.pop("scientific_core_v2")
        plain = _canonical_manifest(manifest)
        original["manifest.json"] = plain
        original["manifest.ed25519.sig"] = get_local_identity().sign(plain)
        old_zip = io.BytesIO()
        with zipfile.ZipFile(old_zip, "w", compression=zipfile.ZIP_DEFLATED) as output:
            for name, raw in original.items():
                output.writestr(name, raw)
        verified = verify_capsule(old_zip.getvalue())
        self.assertEqual(verified["integrity"], "PASS")
        self.assertFalse(verified["scientific_core_v2_verified"])

    def test_existing_v2_without_scientific_core_v3_remains_verifiable(self):
        with zipfile.ZipFile(io.BytesIO(self.sample)) as archive:
            original = {name: archive.read(name) for name in archive.namelist()}
        manifest = json.loads(original["manifest.json"])
        manifest.pop("scientific_core_v3")
        plain = _canonical_manifest(manifest)
        original["manifest.json"] = plain
        original["manifest.ed25519.sig"] = get_local_identity().sign(plain)
        old_zip = io.BytesIO()
        with zipfile.ZipFile(old_zip, "w", compression=zipfile.ZIP_DEFLATED) as output:
            for name, raw in original.items():
                output.writestr(name, raw)
        verified = verify_capsule(old_zip.getvalue())
        self.assertEqual(verified["integrity"], "PASS")
        self.assertTrue(verified["scientific_core_v2_verified"])
        self.assertFalse(verified["scientific_core_v3_verified"])

    def test_changed_signed_manifest_rejected(self):
        with zipfile.ZipFile(io.BytesIO(self.sample)) as archive:
            original = archive.read("manifest.json")
        corrupted = original.replace(b"rivraq-evidence-capsule-v1", b"rivraq-evidence-capsule-v2")
        with self.assertRaises(EvidenceError):
            verify_capsule(altered_archive(self.sample, "manifest.json", corrupted))

    def test_corrupted_signature_rejected(self):
        with self.assertRaisesRegex(EvidenceError, "signature"):
            verify_capsule(altered_archive(self.sample, "manifest.ed25519.sig", bytes(64)))

    def test_corrupted_deflate_stream_is_a_typed_evidence_error(self):
        with zipfile.ZipFile(io.BytesIO(self.sample)) as archive:
            item = archive.getinfo("snapshots/01.geojson")
            offset = item.header_offset + 30 + len(item.filename.encode()) + len(item.extra) + 3
        damaged = bytearray(self.sample)
        damaged[offset] ^= 0x20
        with self.assertRaisesRegex(EvidenceError, "damaged or unreadable"):
            verify_capsule(bytes(damaged))

    def test_unsigned_extra_file_rejected(self):
        output = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(self.sample)) as original, zipfile.ZipFile(output, "w") as modified:
            for name in original.namelist():
                modified.writestr(name, original.read(name))
            modified.writestr("../escape.txt", b"bad")
        with self.assertRaisesRegex(EvidenceError, "unsupported"):
            verify_capsule(output.getvalue())

    def test_untrusted_but_valid_alien_signer(self):
        anchor = public_pem(get_local_identity())
        with tempfile.TemporaryDirectory() as other, patch.dict(os.environ, {"RIVRAQ_DATA_DIR": other}):
            alien = build_capsule(make_fixture())
        report = verify_capsule(alien, trusted_public_pem=anchor)
        self.assertFalse(report["signer_trusted_by_local_anchor"])

    def test_standalone_cli_works_without_network(self):
        package = Path(self.tmp.name) / "test-evidence.zip"
        anchor = Path(self.tmp.name) / "pinned-public.pem"
        package.write_bytes(self.sample)
        anchor.write_bytes(public_pem(get_local_identity()))
        result = subprocess.run(
            [sys.executable, "-m", "rivraq.verify_offline", str(package), "--trusted-public-key", str(anchor)],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["signer_trusted_by_local_anchor"])

    def test_random_bytes_rejected(self):
        with self.assertRaisesRegex(EvidenceError, "valid ZIP"):
            verify_capsule(b"not-a-zip")


if __name__ == "__main__":
    unittest.main()
