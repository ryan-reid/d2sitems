"""Regression tests for d2-gear-advisor query_owned.py."""

from contextlib import redirect_stderr
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parents[1] / '.agents' / 'skills' / 'd2-gear-advisor' / 'scripts'
sys.path.insert(0, str(SCRIPT_DIR))

import query_owned as qo  # noqa: E402


class QueryOwnedTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_pending_transactions_blocks_decoding(self):
        tx_dir = self.dir / 'tx'
        tx_dir.mkdir()
        (tx_dir / 'pending.json').write_text('{}', encoding='utf-8')
        err = io.StringIO()
        with redirect_stderr(err):
            rc = qo.main(['--core', 'soft', '--transactions-dir', str(tx_dir)])
        self.assertEqual(rc, 2)
        self.assertIn('pending BKDiabloEditor transaction', err.getvalue())

    def test_decoded_dir_filtering_and_rune_summary(self):
        stash = {
            'file': 'ModernSharedStashSoftCoreV2.d2i',
            'core': 'soft',
            'items': [
                {
                    'name': 'Grand Matron Bow',
                    'baseName': 'Grand Matron Bow',
                    'itemCode': 'amc',
                    'type': 'Amazon Bow',
                    'quality': 'Superior',
                    'tabIndex': 0,
                    'tabName': 'Shared Stash Tab 1',
                    'invX': 2,
                    'invY': 1,
                    'itemSeed': 111,
                    'socketCount': 4,
                    'openSockets': 4,
                    'stats': [{'id': 'skilltab', 'description': '+3 to Bow and Crossbow Skills (Amazon Only)', 'value': 3}],
                },
                {
                    'name': 'Jah Rune',
                    'baseName': 'Jah Rune',
                    'itemCode': 'r31',
                    'type': 'Rune',
                    'quality': 'Normal',
                    'tabIndex': 1,
                    'tabName': 'Shared Stash Tab 2',
                    'invX': 0,
                    'invY': 0,
                    'itemSeed': 0,
                    'quantity': 2,
                },
            ],
        }
        char = {
            'file': 'BowHero.d2s',
            'core': 'soft',
            'character': {'name': 'BowHero', 'core': 'soft'},
            'items': [
                {
                    'name': 'Windforce',
                    'baseName': 'Hydra Bow',
                    'itemCode': '6lw',
                    'type': 'Bow',
                    'quality': 'Unique',
                    'location': 'Equipped',
                    'invX': 0,
                    'invY': 0,
                    'itemSeed': 999,
                    'flags': ['Ethereal'],
                    'stats': [{'id': 'knock', 'description': 'Knockback', 'value': 1}],
                },
                {
                    'name': 'Jah Rune',
                    'baseName': 'Jah Rune',
                    'itemCode': 'r31',
                    'type': 'Rune',
                    'quality': 'Normal',
                    'location': 'Personal Stash',
                    'invX': 1,
                    'invY': 2,
                    'itemSeed': 0,
                    'quantity': 1,
                },
            ],
            'mercenary': [
                {
                    'name': 'Windforce',
                    'itemCode': '6lw',
                    'type': 'Bow',
                    'quality': 'Unique',
                    'isMercenary': True,
                    'location': 'Mercenary',
                }
            ],
        }
        hc_char = {
            'file': 'HardHero.d2s',
            'core': 'hard',
            'character': {'name': 'HardHero', 'core': 'hard'},
            'items': [
                {
                    'name': 'Ber Rune',
                    'itemCode': 'r30',
                    'type': 'Rune',
                    'quality': 'Normal',
                    'location': 'Inventory',
                    'quantity': 5,
                }
            ],
        }
        (self.dir / 'ModernSharedStashSoftCoreV2.json').write_text(json.dumps(stash), encoding='utf-8')
        (self.dir / 'BowHero.json').write_text(json.dumps(char), encoding='utf-8')
        (self.dir / 'HardHero.json').write_text(json.dumps(hc_char), encoding='utf-8')

        payloads = qo.load_json_dir(self.dir)
        bows = qo.filter_items(payloads, core='soft', item_type='Bow')
        self.assertEqual(len(bows), 2)
        gmb = qo.filter_items(payloads, core='soft', sockets=4, stat='bow and crossbow')
        self.assertEqual(len(gmb), 1)
        self.assertEqual(gmb[0]['code'], 'amc')
        eth = qo.filter_items(payloads, core='soft', ethereal=True)
        self.assertEqual([e['name'] for e in eth], ['Windforce'])

        runes = qo.summarize_runes(payloads, core='soft')
        self.assertEqual(len(runes), 1)
        self.assertEqual((runes[0]['code'], runes[0]['total']), ('r31', 3))


if __name__ == '__main__':
    unittest.main()
