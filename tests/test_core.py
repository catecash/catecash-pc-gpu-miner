import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import DEVICE, worker_command
from solo import compact_size, header_prefix, mining_job, solved_block
from template_work import payout_script


class CoreTests(unittest.TestCase):
    def test_device_listing(self):
        match = DEVICE.match('  ID 2: AMD Radeon RX 7800 XT')
        self.assertEqual(match.groups(), ('2', 'AMD Radeon RX 7800 XT'))

    def test_worker(self):
        self.assertEqual(worker_command('preflight.py', ['--network', 'catecash-devnet'])[-2:],
                         ['--network', 'catecash-devnet'])

    def test_block_serialization(self):
        template = {
            'version': 4, 'previousblockhash': '11' * 32,
            'defaultroots': {'merkleroot': '22' * 32},
            'blockcommitmentshash': '33' * 32,
            'curtime': 100, 'mintime': 99, 'maxtime': 101,
            'bits': '207fffff', 'target': 'ff' * 32,
            'coinbasetxn': {'data': '00'}, 'transactions': [],
        }
        self.assertEqual(len(header_prefix(template)), 108)
        self.assertEqual(len(mining_job(template, '1').split()), 3)
        block = solved_block(template, b'\0' * 32, b'\xfd\x40\x05' + b'\0' * 1344)
        self.assertEqual(len(block), 108 + 32 + 1347 + 1 + 1)
        self.assertEqual(compact_size(253), b'\xfd\xfd\x00')


if __name__ == '__main__':
    unittest.main()
