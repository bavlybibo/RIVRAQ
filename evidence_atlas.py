"""Versioned, unsigned sidecar: Frontier and observed claim-state replay.

This derives observations from exact retained bytes using Passport v4 rules.
It neither changes signed v1–v4 payloads nor supplies missing scientific data.
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime
from decimal import Decimal

from rivraq.claim_passport import make_passport
from rivraq.comcat_revisions import DELETED_STATUSES, parse_comcat_archive
from rivraq.science import EvidenceError, Geodesic, geographic_distance

SCHEMA = 'rivraq-evidence-atlas-trace-v1'
MOMENT_METHODS = frozenset({'mw', 'mww', 'mwc', 'mwb', 'mwr', 'mwp'})

# Evidence types are acquisition/model/scope prerequisites, not probabilities.
PREREQUISITES = {
    'raw': ('source_bytes', 'Exact retained response', 'الاستجابة الأصلية المحفوظة'),
    'prior': ('source_version', 'Earlier included version of this product', 'إصدار أقدم مُدرج للمنتج نفسه'),
    'origin': ('scope', 'An origin product', 'منتج من نوع origin'),
    'comparable': ('method_and_values', 'At least one valid comparable estimate field on nondeleted versions', 'حقل تقدير صالح واحد على الأقل قابل للمقارنة في إصدارين غير محذوفين'),
    'prior_event': ('source_bytes', 'A separately captured complete earlier event response', 'استجابة كاملة أقدم للحدث محفوظة بصورة مستقلة'),
    'covariance': ('validated_model', 'Validated joint location covariance model', 'نموذج تغاير مشترك للموقع خضع للتحقق'),
    'test': ('registered_method', 'A predeclared relocation significance test', 'اختبار دلالة لاختلاف الموقع محدد مسبقًا'),
    'attestation': ('publisher_attestation', 'Publisher signature and independently trusted publisher key', 'توقيع الناشر ومفتاحه الموثوق بصورة مستقلة'),
    'contents': ('source_bytes', 'Retained linked-file bytes and validated digests', 'بايتات الملفات المرتبطة وبصماتها المتحقق منها'),
}


def missing_paths(paths: list[set[str]], observed: set[str]) -> list[list[str]]:
    """Set difference P minus E for each mandatory path; no substitutions."""
    return [sorted(path - observed) for path in paths]


def frontier(claim: dict, passport: dict, pair_available: bool = False) -> dict:
    identifier = claim['id']
    required = {
        'raw_body_integrity': ['raw'], 'same_product_revision': ['raw', 'prior'],
        'tracked_property_revision': ['raw', 'prior'],
        'origin_estimate_revision': ['raw', 'origin', 'prior', 'comparable'],
        'reconstructed_whole_event_history': ['prior_event'],
        'statistically_significant_relocation': ['covariance', 'test'],
        'upstream_publisher_authentication': ['attestation'],
        'linked_product_contents_analysed': ['contents'],
    }[identifier]
    prior = passport['subject']['earlier_included_update_time'] is not None
    blocked = passport['observations'].get('reported_blocked_estimate_value_changes', [])
    available = {'raw'}
    if prior:
        available.add('prior')
    if passport['subject']['product_type'] == 'origin':
        available.add('origin')
    if prior and pair_available and (not blocked or passport['scientific_contract_v4']['qualified_origin_value_revision_observed']):
        available.add('comparable')
    missing = missing_paths([set(required)], available)[0]
    # Not applicable is a scope decision; not observed is an observed absence
    # of a qualifying change. Neither is an acquisition recommendation.
    if claim['verdict'] in {'SUPPORTED', 'NOT_OBSERVED', 'NOT_APPLICABLE'}:
        missing = []
    return {
        'claim_id': identifier, 'verdict': claim['verdict'],
        'paths': [{'id': 'required-evidence', 'substitutable': False,
                   'required': required, 'missing': missing,
                   'acquisition_effort': None}],
        'prerequisites': [{'id': key, 'kind': PREREQUISITES[key][0],
                           'label_en': PREREQUISITES[key][1], 'label_ar': PREREQUISITES[key][2],
                           'available': key in available} for key in required],
        'outcome_checks': claim['required_checks'],
        'exact_reasons': claim['missing_prerequisites'],
        'source_references': claim['evidence'],
        'boundary': 'Missing evidence is not a confidence score; acquiring it permits a test, not a positive result.',
    }


def moment_ratio(earlier: dict | None, later: dict, transition: dict | None) -> dict:
    result = {'status': 'WITHHELD', 'ratio': None, 'quantity': 'seismic_moment_estimate_ratio',
              'formula': 'M0,2/M0,1 = 10^(1.5*(Mw2-Mw1))',
              'units': 'dimensionless; M0 in N m',
              'interpretation': 'Ratio implied by compatible moment-magnitude estimates; not observed radiated energy or physical change to the earthquake.'}
    if not earlier or not transition:
        result['reason'] = 'NO_EARLIER_INCLUDED_VERSION'
        return result
    method = transition['reported_magnitude_method_comparison']
    # Use actual field-state/method gates, including truncated values/deletion.
    a, b = earlier['reported_properties'].get('magnitude'), later['reported_properties'].get('magnitude')
    kinds = [v.get('reported_properties', {}).get('magnitude-type') for v in (earlier, later)]
    states = [v['reported_field_states'].get('magnitude') for v in (earlier, later)]
    if (any(v['status'] in DELETED_STATUSES for v in (earlier, later))
            or any('magnitude' in v.get('display_truncated_fields', []) for v in (earlier, later))
            or states != ['PRESENT', 'PRESENT']):
        result['reason'] = 'UNAVAILABLE_INVALID_OR_DELETED_ESTIMATE'
        return result
    if kinds[0] != kinds[1] or kinds[0] not in MOMENT_METHODS or method['relation'] != 'SAME_REPORTED_METHOD':
        result['reason'] = 'METHOD_NOT_COMPATIBLE_MOMENT_MAGNITUDE'
        return result
    try:
        values = [float(a), float(b)]
        ratio = 10 ** (1.5 * (values[1] - values[0]))
        if not all(math.isfinite(value) for value in [*values, ratio]) or ratio <= 0:
            raise ValueError('nonfinite')
    except (ValueError, TypeError, OverflowError):
        result['reason'] = 'INVALID_NUMERIC_ESTIMATE'
        return result
    result.update(status='SUPPORTED', ratio=ratio, reason='SAME_RECOGNIZED_MOMENT_METHOD', reported_method=kinds[0])
    return result


def point(version: dict) -> dict | None:
    props = version['reported_properties']
    if version['type'] != 'origin' or version['status'] in DELETED_STATUSES:
        return None
    try:
        for key in ('latitude', 'longitude'):
            if version['reported_field_states'][key] != 'PRESENT' or key in version.get('display_truncated_fields', []):
                return None
        lat, lon = float(props['latitude']), float(props['longitude'])
        if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
            return None
    except (KeyError, TypeError, ValueError, OverflowError):
        return None
    return {'latitude': lat, 'longitude': lon, 'source_json_pointer': version['source_json_pointer'],
            'reported_inputs': {key: props[key] for key in ('latitude', 'longitude')},
            'precision_basis': 'Retained decimal text; numerical precision is not location accuracy'}


def estimate_deltas(transition: dict | None, product_type: str) -> list[dict]:
    """Exact descriptive differences only after existing v4 field qualification."""
    if product_type != 'origin' or not transition:
        return []
    result = []
    for change in transition['reported_qualified_estimate_value_changes']:
        field = change['field']
        if field in {'depth', 'depth-km'}:
            delta = Decimal(str(change['after'])) - Decimal(str(change['before']))
            unit = 'km'
        elif field in {'eventtime', 'origin-time'}:
            before, after = [datetime.fromisoformat(str(change[key]).replace('Z', '+00:00')) for key in ('before', 'after')]
            elapsed = after - before
            delta = Decimal(elapsed.days * 86400 + elapsed.seconds) + Decimal(elapsed.microseconds) / Decimal(1000000)
            unit = 's'
        else:
            continue
        result.append({'field': field, 'unit': unit, 'delta_decimal': str(delta.normalize()),
                       'before_reported': change['before'], 'after_reported': change['after'],
                       'interpretation': 'Selected minus earlier reported estimate; not physical event change or statistical significance'})
    return result


def local_comparison(earlier: dict | None, selected: dict | None) -> dict:
    """Earlier-centered WGS84 azimuthal-equidistant display, without jitter."""
    result = {'status': 'UNAVAILABLE', 'units': 'km', 'projection': 'WGS84 azimuthal equidistant, centered on earlier included point',
              'significance': 'WITHHELD', 'basemap_detail': False,
              'interpretation': 'Coordinates compare source estimates; no physical movement, uncertainty area or statistical significance is inferred.'}
    if not earlier or not selected:
        return {**result, 'reason': 'NO_VALID_ORIGIN_COORDINATE_PAIR'}
    if Geodesic is None:
        return {**result, 'reason': 'WGS84_LIBRARY_UNAVAILABLE'}
    inverse = Geodesic.WGS84.Inverse(earlier['latitude'], earlier['longitude'], selected['latitude'], selected['longitude'])
    distance = inverse['s12'] / 1000
    if distance > 500:
        return {**result, 'reason': 'SEPARATION_EXCEEDS_500_KM_LOCAL_DISPLAY_POLICY'}
    coincident = distance == 0
    azimuth = None if coincident else inverse['azi1']
    east = 0.0 if coincident else distance * math.sin(math.radians(azimuth))
    north = 0.0 if coincident else distance * math.cos(math.radians(azimuth))
    return {**result, 'status': 'AVAILABLE', 'distance_km': distance, 'coincident': coincident,
            'initial_azimuth_degrees': azimuth,
            'earlier': {**earlier, 'east_km': 0.0, 'north_km': 0.0},
            'selected': {**selected, 'east_km': east, 'north_km': north},
            'formula': 'E=s*sin(azi1), N=s*cos(azi1); s from WGS84 inverse; one uniform display scale'}


def atlas_trace(raw: bytes, source_url: str, captured_at: str, provenance: str,
                source: str, product_type: str, code: str, update_millis: int,
                headers: dict | None = None) -> dict:
    report = parse_comcat_archive(raw, source_url, captured_at, provenance)
    chain = next((c for c in report['chains'] if (c['source'], c['type'], c['code']) == (source, product_type, code)), None)
    if chain is None or not any(v['update_millis'] == update_millis for v in chain['versions']):
        raise EvidenceError('Select an actual included source/type/code/update-time identity')
    if len(chain['versions']) > 400:
        raise EvidenceError('Atlas replay supports at most 400 included versions per chain; original bytes remain available')
    passports = [make_passport(raw, source_url, captured_at, provenance, source, product_type, code,
                              v['update_millis'], version=4, capture_headers=headers, _parsed_report=report)
                 for v in chain['versions']]
    index = next(i for i, v in enumerate(chain['versions']) if v['update_millis'] == update_millis)
    selected, current = chain['versions'][index], passports[index]
    earlier = chain['versions'][index-1] if index else None
    transition = chain['adjacent_transitions'][index-1] if index else None
    rows = []
    for i, (version, passport) in enumerate(zip(chain['versions'], passports)):
        states = {c['id']: c['verdict'] for c in passport['claims']}
        changes = []
        if i:
            changes = [{'claim_id': key, 'before': rows[-1]['states'][key], 'after': value}
                       for key, value in states.items() if rows[-1]['states'][key] != value]
        observed = chain['adjacent_transitions'][i-1] if i else None
        rows.append({'update_millis': version['update_millis'], 'update_time': version['update_time'],
                     'source_json_pointer': version['source_json_pointer'], 'product_object_sha256': version['product_object_sha256'],
                     'status': version['status'], 'states': states, 'changed_verdicts': changes,
                     'observed_transition': observed,
                     'explanation_basis': 'V4 replay on this version and its adjacent earlier included same-product version; changed fields are dependencies, not proven causes.'})
    geometry = None
    a, b = point(earlier) if earlier else None, point(selected)
    if a and b:
        distance, model = geographic_distance(a['latitude'], a['longitude'], b['latitude'], b['longitude'])
        geometry = {'meters': distance*1000, 'kilometers': distance, 'model': model, 'inputs': [a, b],
                    'significance': 'WITHHELD', 'reason': 'Joint uncertainty/covariance and a validated inference model are absent.'}
    digest = hashlib.sha256(raw).hexdigest()
    doc = json.loads(raw)
    context_point = None
    coords = (doc.get('geometry') or {}).get('coordinates')
    if isinstance(coords, list) and len(coords) >= 2:
        if all(type(v) in {int, float} and math.isfinite(v) for v in coords[:2]) and -180 <= coords[0] <= 180 and -90 <= coords[1] <= 90:
            context_point = {'longitude': coords[0], 'latitude': coords[1],
                             'source_json_pointer': '/geometry/coordinates',
                             'scope': 'Current event summary geometry, not the selected product version'}
    base = f'urn:rivraq:atlas:{digest}:{source}:{product_type}:{code}:{update_millis}'
    quality = {'source_identity': 'Declared source query; publisher signature not independently verified',
               'tracked_field_completeness': {'present': sum(s == 'PRESENT' for s in selected['reported_field_states'].values()),
                                             'total_tracked_fields': len(selected['reported_field_states'])},
               'acquisition_clock': {'value': captured_at, 'basis': current['capture_metadata']['local_capture_clock_basis']},
               'comparability': current['scientific_contract_v4']['magnitude_method_relation'],
               'coverage': {'included_versions_this_product': len(rows), 'exhaustive_event_history': False},
               'independent_validation': 'NOT_COMPLETED'}
    graph = [{'@id': base+':raw', '@type': 'prov:Entity', 'rivraq:sha256': digest},
             {'@id': base+':software', '@type': 'prov:SoftwareAgent', 'rivraq:role': 'Local rule evaluator, not publisher'},
             {'@id': base+':replay', '@type': 'prov:Activity', 'prov:used': {'@id': base+':raw'},
              'prov:wasAssociatedWith': {'@id': base+':software'}},
             {'@id': base, '@type': ['prov:Entity', 'dqv:QualityMetadata'],
              'prov:wasGeneratedBy': {'@id': base+':replay'}, 'prov:wasDerivedFrom': {'@id': base+':raw'}}]
    for key, value in quality.items():
        graph.append({'@id': base+':quality:'+key, '@type': 'dqv:QualityMeasurement',
                      'dqv:computedOn': {'@id': base+':raw'}, 'dqv:isMeasurementOf': {'@id': 'rivraq:'+key},
                      'dqv:value': json.dumps(value, ensure_ascii=False, sort_keys=True)})
    return {'schema': SCHEMA, 'signed': False, 'passport': current, 'selected_index': index,
            'event_id': report['event_id'], 'place': report['place'], 'source_sha256': digest,
            'chain_identity': {'source': source, 'type': product_type, 'code': code},
            'selected_version': selected, 'selected_point': b, 'earlier_point': a, 'context_point': context_point,
            'transition': transition, 'geometry': geometry, 'local_comparison': local_comparison(a, b),
            'estimate_deltas': estimate_deltas(transition, product_type),
            'moment_ratio': moment_ratio(earlier, selected, transition),
            'frontier': [frontier(c, current, bool(a and b) or bool(transition and transition['reported_qualified_estimate_value_changes'])) for c in current['claims']], 'stability': rows,
            'quality_dimensions': quality,
            'provenance': {'@context': {'prov': 'http://www.w3.org/ns/prov#', 'dqv': 'http://www.w3.org/ns/dqv#',
                                       'rivraq': 'urn:rivraq:v029:'}, '@graph': graph},
            'raw_version_bytes_comparison': 'NOT_AVAILABLE: included products are JSON objects within one exact retained response; normalized object hashes are not original per-version HTTP bytes.',
            'limits': ['No interpolated or undiscovered versions', 'No independent version sample count or accuracy estimate',
                       'No publisher attestation, physical movement, causal effect, hazard or energy observation',
                       'Unsigned sidecar; the separate Passport v4 ZIP signs original bytes and its own claims']}
