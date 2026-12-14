"""Private browser transport. No networking or server components."""
import base64
import io
import zipfile
import json
import os
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit, parse_qsl

os.environ['RIVRAQ_DATA_DIR'] = '/session'
from rivraq.evidence_corpus import CAPTURE_CLOCKS, EVENTS, _pinned_bytes
from rivraq.comcat_revisions import parse_comcat_archive, official_query
from rivraq.evidence_atlas import atlas_trace
from rivraq.claim_passport import make_signed_bundle, verify_signed_bundle, make_passport
from rivraq.capsule import get_local_identity, public_pem, verify_capsule
from rivraq.data_quality import audit_feed, catalog_feed
from rivraq.science import Geodesic, Snapshot, report_for
from rivraq.claim_survival import replay_origin_assertions
from rivraq.evidence_criticality import inspect_critical_evidence

assert Geodesic is not None
anchor = public_pem(get_local_identity())
sources = {i: (_pinned_bytes(i), official_query(i), CAPTURE_CLOCKS[i], 'official-curated') for i in EVENTS}
reports = {i: dict(parse_comcat_archive(*src), http_headers={}) for i, src in sources.items()}
feed = (_pinned_bytes('4p5_week'), 'https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson',
        'Saved 2026-11-29 17:20:10 UTC; local filesystem write time')


def admit_signer_key(payload):
    """Browser trust boundary: only bounded, canonical Ed25519 SPKI PEM.

    Check before the shared verifier invokes the generic PEM loader. This
    deliberately excludes certificates, other key algorithms and ASN.1 shapes.
    """
    if not 0 < len(payload) <= 10_000_000:
        raise ValueError('archive size')
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        members = [item for item in archive.infolist() if item.filename == 'signer_public.pem']
        if len(members) != 1 or not 0 < members[0].file_size <= 128:
            raise ValueError('signer member')
        pem = archive.read(members[0])
    lines = pem.splitlines()
    if len(lines) != 3 or lines[0] != b'-----BEGIN PUBLIC KEY-----' or lines[2] != b'-----END PUBLIC KEY-----':
        raise ValueError('signer PEM')
    der = base64.b64decode(lines[1], validate=True)
    # RFC 8410: sequence, Ed25519 OID (1.3.101.112), 32-byte bit string.
    if len(der) != 44 or der[:12] != bytes.fromhex('302a300506032b6570032100'):
        raise ValueError('signer must be Ed25519 SPKI')
    if lines[1] != base64.b64encode(der):
        raise ValueError('noncanonical base64')


def route(url, body):
    parsed = urlsplit(url)
    path = parsed.path
    args = dict(parse_qsl(parsed.query))
    if path == '/api/comcat/cases':
        keys = ('event_id','place','raw_sha256','raw_byte_count','genuine_version_chains',
                'superseded_product_versions','captured_at','provenance')
        return dict(curated_cases=[{k: r[k] for k in keys} for r in reports.values()], locally_captured_events=[])
    if path == '/api/signer/public-key':
        return anchor
    if path == '/api/research/quality':
        return audit_feed(*feed)
    if path == '/api/research/catalog':
        return catalog_feed(*feed)
    if path == '/api/official-curated':
        i = 'us6000ue97'
        return report_for([Snapshot(raw=_pinned_bytes(i), source_url='https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid='+i,
                                    captured_at=CAPTURE_CLOCKS[i], provenance='official-curated')])
    if path == '/api/passport/verify':
        admit_signer_key(body)
        return verify_signed_bundle(body, anchor)
    if path == '/api/verify':
        admit_signer_key(body)
        return verify_capsule(body, anchor)
    if path == '/api/atlas-file':
        i = json.loads(body).get('id')
        if not isinstance(i,str) or not re.fullmatch('[a-zA-Z0-9_-]{3,48}', i):
            raise ValueError('identifier')
        raw = (body, official_query(i), datetime.now(timezone.utc).isoformat().replace('+00:00','Z'), 'user-provided')
        history = parse_comcat_archive(*raw)
        chain = next(c for c in history['chains'] if not args.get('source') or
                     (c['source'],c['type'],c['code']) == (args['source'],args['product_type'],args['code']))
        t = atlas_trace(*raw,chain['source'],chain['type'],chain['code'],
                        int(args.get('update_millis',chain['versions'][-1]['update_millis'])))
        return make_signed_bundle(body,t['passport']) if args.get('bundle')=='true' else dict(history=history,trace=t)
    base, i = path.rsplit('/',1)
    raw = sources[i]
    if base == '/api/comcat/case':
        return reports[i]
    if base == '/api/comcat/raw':
        return raw[0]
    chain = (args['source'],args['product_type'],args['code'])
    if base == '/api/comcat/replay':
        return replay_origin_assertions(reports[i],source=chain[0],product_type=chain[1],code=chain[2])
    sel = (*raw,*chain,int(args['update_millis']))
    if base == '/api/atlas':
        return atlas_trace(*sel,{})
    if base == '/api/passport/criticality':
        return inspect_critical_evidence(*sel,capture_headers={})
    if base in ('/api/passport','/api/passport/bundle'):
        passport = make_passport(*sel,capture_headers={},version=4)
        return make_signed_bundle(raw[0],passport) if base.endswith('/bundle') else passport
    raise ValueError('Desktop only')


def dispatch(url, array):
    try:
        value = route(url,bytes(array.to_py()))
        if isinstance(value,bytes):
            return 'B'+base64.b64encode(value).decode()
        return 'J'+json.dumps(value,allow_nan=False)
    except Exception:
        return 'E'
