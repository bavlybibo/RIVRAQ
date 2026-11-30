"""Synthetic adversarial inputs, never upstream observations or validation labels."""
import io
import json
import hashlib
import os
import tempfile
import unittest
import zipfile
from unittest.mock import patch

from fastapi.testclient import TestClient
from rivraq.app import app
from rivraq.capsule import build_capsule, _canonical_manifest, get_local_identity
from rivraq.claim_passport import canonical, make_passport, make_signed_bundle
from rivraq.comcat_revisions import official_query
from rivraq.evidence_corpus import _pinned_bytes, CAPTURE_CLOCKS
from rivraq.science import make_fixture


def resign(bundle, mutate):
    with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    manifest = json.loads(files['manifest.json'])
    mutate(manifest, files)
    files['manifest.json'] = _canonical_manifest(manifest)
    files['manifest.ed25519.sig'] = get_local_identity().sign(files['manifest.json'])
    result = io.BytesIO()
    with zipfile.ZipFile(result, 'w') as archive:
        for name, body in files.items():
            archive.writestr(name, body)
    return result.getvalue()


class AuditRegressions(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        env = patch.dict(os.environ, {'RIVRAQ_DATA_DIR': folder.name})
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def test_signed_capsule_with_nonstring_member_name_is_controlled_rejection(self):
        original = build_capsule(make_fixture())
        for key in ('name', 'provenance', 'source_url', 'captured_at'):
            with self.subTest(key=key):
                bundle = resign(original, lambda manifest, _: manifest['snapshots'][0].update({key: []}))
                self.assertEqual(self.client.post('/api/verify', content=bundle).status_code, 422)

    def test_signed_passport_with_malformed_schema_or_capture_metadata_is_rejected(self):
        event = 'us6000ue3p'
        raw = _pinned_bytes(event)
        passport = make_passport(raw, official_query(event), CAPTURE_CLOCKS[event],
                                 'official-curated', 'us', 'origin', event, 1795886066040,
                                 version=4)
        original = make_signed_bundle(raw, passport)
        for field, value in [('schema', []), ('capture_metadata', []),
                             ('capture_metadata', {'http_response_headers_recorded': []})]:
            with self.subTest(field=field, value=value):
                def mutate(manifest, files):
                    altered = json.loads(files['passport.json'])
                    altered[field] = value
                    files['passport.json'] = canonical(altered)
                    manifest['passport_sha256'] = hashlib.sha256(files['passport.json']).hexdigest()
                bundle = resign(original, mutate)
                self.assertEqual(self.client.post('/api/passport/verify', content=bundle).status_code, 422)

    def test_deeply_nested_import_is_controlled_rejection(self):
        self.assertEqual(self.client.post('/api/source/import',
                         content=b'[' * 2000 + b'0' + b']' * 2000).status_code, 422)

    @patch('rivraq.app._open_official')
    def test_official_fetch_rejects_wrong_event_before_persisting(self, mock):
        reply = mock.return_value.__enter__.return_value
        document = json.loads(make_fixture()[0].raw)
        document['id'] = 'usDIFFERENT'
        reply.status = 200
        reply.geturl.return_value = 'https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=usREQUESTED'
        reply.headers = {'Content-Type': 'application/json'}
        reply.read.return_value = json.dumps(document).encode()
        self.assertEqual(self.client.post('/api/usgs/fetch', json={'event_id': 'usREQUESTED'}).status_code, 502)
        self.assertEqual(self.client.get('/api/captures').json()['events'], [])

    @patch('rivraq.app._open_official')
    def test_official_non_json_content_type_is_rejected_before_read(self, mock):
        reply = mock.return_value.__enter__.return_value
        reply.status = 200
        reply.geturl.return_value = 'https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=usREQUESTED'
        reply.headers = {'Content-Type': 'text/html'}
        self.assertEqual(self.client.post('/api/usgs/fetch', json={'event_id': 'usREQUESTED'}).status_code, 502)
        reply.read.assert_not_called()

    def test_bundled_capture_clocks_survive_release_relocation(self):
        source = self.client.get('/api/official-curated').json()['snapshots'][0]
        self.assertEqual(source['captured_at'], CAPTURE_CLOCKS['us6000ue97'])
        case = self.client.get('/api/comcat/case/us6000ue3p?view=curated').json()
        self.assertEqual(case['captured_at'], CAPTURE_CLOCKS['us6000ue3p'])

    @patch('rivraq.app._open_official')
    def test_capture_payloads_are_bounded_before_json_parsing_or_network(self, mock):
        for endpoint in ('/api/usgs/fetch', '/api/comcat/fetch'):
            self.assertEqual(self.client.post(endpoint, content=b' ' * 4097).status_code, 413)
            self.assertEqual(self.client.post(endpoint, json=[]).status_code, 422)
        mock.assert_not_called()

    @patch('rivraq.evidence_corpus._source_path')
    def test_bundled_sources_fail_closed_against_frozen_digests(self, path):
        path.return_value.read_bytes.return_value = b'{"synthetic":"tampered test body"}'
        for endpoint in ('/api/comcat/cases', '/api/comcat/case/us6000ue3p?view=curated',
                         '/api/research/quality', '/api/research/catalog'):
            result = self.client.get(endpoint)
            self.assertEqual(result.status_code, 503)
            self.assertIn('SHA-256 mismatch', result.json()['detail'])
