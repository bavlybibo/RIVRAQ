"""Actual archived replay plus explicitly synthetic adversarial Atlas cases."""
import hashlib
import json
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from rivraq.app import app
from rivraq.claim_passport import make_passport, canonical, verify_signed_bundle
from rivraq.comcat_revisions import official_query
from rivraq.evidence_atlas import atlas_trace, missing_paths, local_comparison
from geographiclib.geodesic import Geodesic
import math
from rivraq.evidence_corpus import _pinned_bytes, CAPTURE_CLOCKS

ID='RIVRAQ-QA-ATLAS'
CLOCK='2026-12-02T00:00:00Z'
START=1795860000000


def synthetic(values=None):
    values=values or [{}, {'magnitude':'5.1'}]
    products=[]
    for i, change in enumerate(values):
        props={'latitude':'53.7','longitude':'158.0','depth':'10','magnitude':'5.0',
               'magnitude-type':'mww','eventtime':'2026-11-28T10:00:00Z'}
        props.update(change)
        status=props.pop('_status','UPDATE')
        products.append({'source':'us','type':'origin','code':ID,'updateTime':START+i*1000,
                         'status':status,'properties':props})
    return json.dumps({'type':'Feature','id':ID,'geometry':{'type':'Point','coordinates':[158,53.7,10]},
                       'properties':{'place':'SYNTHETIC QA ONLY','products':{'origin':products}}}).encode()


def trace_for(raw, index=1):
    return atlas_trace(raw,official_query(ID),CLOCK,'user-provided','us','origin',ID,START+index*1000)


class EvidenceAtlasTests(unittest.TestCase):
    def test_actual_archived_versions_and_precise_geodesic(self):
        raw=_pinned_bytes('us6000ue3p')
        trace=atlas_trace(raw,official_query('us6000ue3p'),CAPTURE_CLOCKS['us6000ue3p'],
                          'official-curated','us','origin','us6000ue3p',1795886066040)
        self.assertEqual(len(trace['stability']),2)
        self.assertEqual(trace['stability'][0]['states']['origin_estimate_revision'],'INSUFFICIENT_EVIDENCE')
        self.assertEqual(trace['stability'][1]['states']['origin_estimate_revision'],'SUPPORTED')
        self.assertAlmostEqual(trace['geometry']['meters'],5910.86472323884,places=5)
        self.assertEqual(trace['geometry']['significance'],'WITHHELD')
        self.assertEqual(trace['source_sha256'],hashlib.sha256(raw).hexdigest())
        self.assertEqual(trace['selected_point']['source_json_pointer'],'/properties/products/origin/0')

    def test_moment_ratio_is_not_observed_energy(self):
        trace=trace_for(synthetic())
        self.assertAlmostEqual(trace['moment_ratio']['ratio'],10**.15)
        self.assertEqual(trace['moment_ratio']['quantity'],'seismic_moment_estimate_ratio')
        self.assertIn('not observed radiated energy',trace['moment_ratio']['interpretation'])

    def test_actual_depth_and_origin_time_differences_exclude_administrative_status(self):
        raw=_pinned_bytes('us6000ue3p')
        trace=atlas_trace(raw,official_query('us6000ue3p'),CAPTURE_CLOCKS['us6000ue3p'],
                          'official-curated','us','origin','us6000ue3p',1795886066040)
        deltas={r['field']:r for r in trace['estimate_deltas']}
        self.assertEqual(deltas['depth']['delta_decimal'],'2.578')
        self.assertEqual(deltas['eventtime']['delta_decimal'],'0.694')
        self.assertEqual(set(deltas),{'depth','eventtime'})
        self.assertNotIn('evaluation-status',deltas)

    def test_missing_and_deleted_depth_time_do_not_become_zero_differences(self):
        for change in ({'depth':None,'eventtime':None},{'_status':'DELETE','depth':'11'},
                       {'depth':'NaN','eventtime':'invalid'}):
            self.assertEqual(trace_for(synthetic([{},change]))['estimate_deltas'],[])

    def test_local_projection_preserves_wgs84_distance_and_recovers_source_coordinates(self):
        a={'latitude':53.7187,'longitude':158.0792};b={'latitude':53.7048,'longitude':157.9928}
        view=local_comparison(a,b);p=view['selected']
        self.assertAlmostEqual(math.hypot(p['east_km'],p['north_km']),5.91086472323884,places=10)
        self.assertLess(p['east_km'],0);self.assertLess(p['north_km'],0)
        restored=Geodesic.WGS84.Direct(a['latitude'],a['longitude'],view['initial_azimuth_degrees'],view['distance_km']*1000)
        self.assertAlmostEqual(restored['lat2'],b['latitude'],places=9)
        self.assertAlmostEqual(restored['lon2'],b['longitude'],places=9)
        self.assertEqual(view['significance'],'WITHHELD')

    def test_local_projection_antimeridian_uses_short_ellipsoidal_path(self):
        view=local_comparison({'latitude':0,'longitude':179.99},{'latitude':0,'longitude':-179.99})
        self.assertAlmostEqual(view['selected']['east_km'],2.22638981586,places=8)
        self.assertAlmostEqual(view['selected']['north_km'],0,places=10)
        self.assertEqual(view['selected']['longitude'],-179.99)

    def test_local_projection_coincident_points_are_not_artificially_separated(self):
        view=local_comparison({'latitude':10,'longitude':180},{'latitude':10,'longitude':-180})
        self.assertTrue(view['coincident']);self.assertIsNone(view['initial_azimuth_degrees'])
        self.assertEqual(view['selected']['east_km'],0);self.assertEqual(view['selected']['north_km'],0)

    def test_local_projection_unavailable_states_never_invent_a_view(self):
        self.assertEqual(local_comparison(None,{'latitude':0,'longitude':0})['status'],'UNAVAILABLE')
        with patch('rivraq.evidence_atlas.Geodesic',None):
            self.assertEqual(local_comparison({'latitude':0,'longitude':0},{'latitude':1,'longitude':1})['reason'],'WGS84_LIBRARY_UNAVAILABLE')
        self.assertEqual(local_comparison({'latitude':0,'longitude':0},{'latitude':30,'longitude':30})['status'],'UNAVAILABLE')

    def test_changed_or_missing_methods_withhold_moment_and_numeric_claim(self):
        for method in ('mb',None,'mwr'):
            with self.subTest(method=method):
                trace=trace_for(synthetic([{}, {'magnitude':'5.1','magnitude-type':method}]))
                self.assertIsNone(trace['moment_ratio']['ratio'])
                self.assertEqual(trace['stability'][1]['states']['origin_estimate_revision'],'INSUFFICIENT_EVIDENCE')
                f=next(f for f in trace['frontier'] if f['claim_id']=='origin_estimate_revision')
                self.assertIn('comparable',f['paths'][0]['missing'])

    def test_deleted_missing_truncated_and_invalid_never_become_measurements(self):
        for changes in ({'magnitude':None},{'magnitude':'5.1'+' '*95+'invalid'},
                        {'magnitude':'NaN'},{'_status':'DELETE','magnitude':'5.1'}):
            with self.subTest(changes=changes):
                trace=trace_for(synthetic([{},changes]))
                self.assertIsNone(trace['moment_ratio']['ratio'])
                self.assertNotEqual(trace['stability'][1]['states']['origin_estimate_revision'],'SUPPORTED')

    def test_invalid_coordinate_pair_withholds_distance(self):
        for changes in ({'latitude':None},{'latitude':'91'},{'longitude':'158'+' '*95+'x'},{'_status':'DELETE'}):
            self.assertIsNone(trace_for(synthetic([{},changes]))['geometry'])

    def test_stability_is_adjacent_not_interpolated_or_iid(self):
        trace=trace_for(synthetic([{}, {'magnitude':'5.1'},{'magnitude':'5.0'}]),2)
        self.assertEqual(len(trace['stability']),3)
        self.assertEqual(trace['stability'][-1]['states']['origin_estimate_revision'],'SUPPORTED')
        self.assertEqual(trace['quality_dimensions']['coverage']['included_versions_this_product'],3)
        self.assertFalse(trace['quality_dimensions']['coverage']['exhaustive_event_history'])
        self.assertIn('NOT_AVAILABLE',trace['raw_version_bytes_comparison'])

    def test_frontier_never_calls_a_nonobserved_change_missing_evidence(self):
        trace=trace_for(synthetic([{},{}]))
        frontier=next(f for f in trace['frontier'] if f['claim_id']=='origin_estimate_revision')
        self.assertEqual(frontier['verdict'],'NOT_OBSERVED')
        self.assertEqual(frontier['paths'][0]['missing'],[])
        self.assertIsNone(frontier['paths'][0]['acquisition_effort'])
        self.assertFalse(frontier['paths'][0]['substitutable'])
        self.assertEqual(missing_paths([{'a','b'},{'c'}],{'a'}),[['b'],['c']])

    def test_scope_guardrails_and_provenance_stay_explicit(self):
        trace=trace_for(synthetic())
        for identifier in ('statistically_significant_relocation','upstream_publisher_authentication',
                           'reconstructed_whole_event_history','linked_product_contents_analysed'):
            f=next(f for f in trace['frontier'] if f['claim_id']==identifier)
            self.assertEqual(f['verdict'],'WITHHELD')
            self.assertTrue(f['paths'][0]['missing'])
        self.assertFalse(trace['signed'])
        self.assertEqual(trace['quality_dimensions']['independent_validation'],'NOT_COMPLETED')
        self.assertIn('dqv',trace['provenance']['@context'])

    def test_sidecar_passport_is_identical_to_existing_v4(self):
        raw=synthetic()
        trace=trace_for(raw)
        old=make_passport(raw,official_query(ID),CLOCK,'user-provided','us','origin',ID,START+1000,version=4)
        self.assertEqual(canonical(trace['passport']),canonical(old))

    def test_local_upload_is_not_saved_as_an_official_capture_and_exports_original_bytes(self):
        with tempfile.TemporaryDirectory() as folder,patch.dict('os.environ',{'RIVRAQ_DATA_DIR':folder}),TestClient(app) as client:
            raw=synthetic()
            reply=client.post('/api/atlas-file',content=raw)
            self.assertEqual(reply.status_code,200,reply.text)
            self.assertEqual(reply.json()['trace']['passport']['capture_metadata']['acquisition_class'],'user-provided')
            self.assertEqual(client.get('/api/comcat/cases').json()['locally_captured_events'],[])
            exported=client.post('/api/atlas-file?bundle=true',content=raw)
            self.assertEqual(exported.status_code,200)
            self.assertEqual(verify_signed_bundle(exported.content)['integrity'],'PASS')
            for bad in (b'[]',b'invalid',b'{' + b' '*5_000_001):
                self.assertIn(client.post('/api/atlas-file',content=bad).status_code,(413,422))


if __name__=='__main__':unittest.main()
