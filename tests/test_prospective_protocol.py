"""SYNTHETIC admission tests; no heldout observations or human labels."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from rivraq.phase2_holdout import (ANNOTATION_PROTOCOL_ID, PROSPECTIVE_START, PROSPECTIVE_END,
                                  PROSPECTIVE_SEED, PROSPECTIVE_TARGET,
                                  evaluate_blind_review, require_prospective_protocol)
from rivraq.science import EvidenceError


class ProspectiveProtocolTests(unittest.TestCase):
    def test_policy_and_published_local_protocol_agree(self):
        document = json.loads((Path(__file__).resolve().parents[1] / 'data' /
                               'phase2_prospective_protocol_v0.28.json').read_bytes())
        self.assertEqual(document['protocol_id'], ANNOTATION_PROTOCOL_ID)
        self.assertEqual(document['frame_utc_start_inclusive'], PROSPECTIVE_START)
        self.assertEqual(document['frame_utc_end_exclusive'], PROSPECTIVE_END)
        self.assertEqual(document['selection_seed'], PROSPECTIVE_SEED)
        self.assertEqual(document['target_event_clusters'], PROSPECTIVE_TARGET)

    def test_only_fixed_future_window_seed_and_target_can_be_scored(self):
        fixed = {'window_utc': {'start_inclusive': PROSPECTIVE_START, 'end_exclusive': PROSPECTIVE_END},
                 'sample': {'seed': PROSPECTIVE_SEED, 'requested_event_clusters': PROSPECTIVE_TARGET}}
        require_prospective_protocol(fixed)
        for name, value in [('seed', 'chosen-after-inspection'), ('requested_event_clusters', 4)]:
            with self.subTest(name=name), self.assertRaisesRegex(EvidenceError, 'prospective protocol'):
                require_prospective_protocol({**fixed, 'sample': {**fixed['sample'], name: value}})

    def test_retrospective_window_cannot_reach_scoring_under_prospective_name(self):
        frozen = {
            'frame': {'source_acquisition_grade': 'RECORDED_OFFICIAL_HTTPS_HTTP_200_LOCALLY_UNATTESTED'},
            'window_utc': {'start_inclusive': '2026-11-15', 'end_exclusive': '2026-11-22'},
            'sample': {'seed': 'RIVRAQ-PHASE2-DEC2026-v1', 'requested_event_clusters': 24},
        }
        with patch('rivraq.phase2_holdout.load_selection', return_value=frozen), \
                patch('rivraq.phase2_holdout.audit_captures', side_effect=AssertionError('must not read labels/captures')):
            with self.assertRaisesRegex(EvidenceError, 'prospective protocol'):
                evaluate_blind_review(Path('synthetic-unused-folder'))
