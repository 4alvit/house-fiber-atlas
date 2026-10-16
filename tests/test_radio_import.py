"""Private offline radio imports with entirely fictional portal data."""
import hashlib
import json
from email.message import EmailMessage
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import import_mist_radios as radio


def archive(name='fictional-ap', width='80 MHz'):
    lines = [
        'Access Points :', name, 'Switch Name', 'fictional-switch',
        'Switch Description', 'Synthetic test device', 'Port ID', '3',
        'Properties', 'Model', 'AP63', 'Version', 'test-version',
        'Location', 'Fictional lab', 'Capabilities',
        'Power Mode', 'Power Source', 'LLDP', 'Power Allocated', '25.5 W',
        'Power Requested', '25.5 W', 'Power Required', '25.5 W',
        'Operating Mode', 'Full Power', 'Status',
        'Dual Band Radio Config', 'Band', '2.4 GHz', 'Channel', '6',
        'Channel Width', '20 MHz', 'Power', 'Use site setting', 'Enable', 'Yes',
        'Dual Band Radio Statistics', 'Channel', '6', 'Channel Width', '20 MHz',
        'Power', '12 dBm', 'No. Clients', '0',
        '5 GHz Configuration', 'Channel', '36', 'Channel Width', width,
        'Power', '18 dBm', 'Enable', 'Yes',
        '5 GHz Statistics', 'Channel', '36 40 44 48', 'Power', '17 dBm',
        'Channel Width', '80 MHz', 'No. Clients', '2', 'AeroScout & CenTrak',
    ]
    message = EmailMessage()
    message['Date'] = 'Thu, 01 Jan 2026 00:00:00 +0000'
    message.set_content('<html><script>private-script-must-not-run</script>' +
                        ''.join('<div>' + line + '</div>' for line in lines) +
                        '</html>', subtype='html')
    return message.as_bytes()


class RadioImportTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.input = self.base / 'snapshot.mhtml'
        self.input.write_bytes(archive())
        self.manifest = self.base / 'import.json'
        self.value = {'review_date': '2026-10-15', 'archives': [
            {'path': self.input.name, 'expected_ap_name': 'fictional-ap'}]}
        self.save()
        self.output = self.base / 'new-output'

    def save(self):
        self.manifest.write_text(json.dumps(self.value))

    def cli(self, *extra):
        return subprocess.run([sys.executable, *extra, str(ROOT / 'scripts/import_mist_radios.py'),
                               '--manifest', str(self.manifest), '--output', str(self.output)],
                              cwd=self.base, capture_output=True, text=True)

    def test_explicit_import_retains_evidence_and_private_permissions(self):
        stored = ROOT / 'source/mist-radio-snapshot.json'
        before = stored.read_bytes() if stored.exists() else None
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {'archive_count': 1})
        report = json.loads((self.output / 'mist-radio-snapshot.json').read_text())
        row = report['access_points'][0]
        self.assertEqual(row, radio.parse_archive(self.input))
        self.assertEqual(row['radio5']['bonded_20mhz_channels'], [36, 40, 44, 48])
        self.assertEqual(row['power']['allocated_w'], 25.5)
        self.assertIn('not publication clearance', report['redaction'])
        receipt = json.loads((self.output / 'import-receipt.json').read_text())
        self.assertEqual(receipt['manifest_sha256'], hashlib.sha256(self.manifest.read_bytes()).hexdigest())
        self.assertEqual(receipt['output_sha256'], hashlib.sha256((self.output / 'mist-radio-snapshot.json').read_bytes()).hexdigest())
        self.assertEqual(self.output.stat().st_mode & 0o777, 0o700)
        self.assertTrue(all(p.stat().st_mode & 0o777 == 0o600 for p in self.output.iterdir()))
        self.assertEqual(before, stored.read_bytes() if stored.exists() else None)

    def test_order_and_identity_come_from_manifest(self):
        second = self.base / 'second.mhtml'
        second.write_bytes(archive('second-ap'))
        self.value['archives'].insert(0, {'path': str(second), 'expected_ap_name': 'second-ap'})
        self.save()
        radio.import_radios(self.manifest, self.output)
        report = json.loads((self.output / 'mist-radio-snapshot.json').read_text())
        self.assertEqual([row['ap_name'] for row in report['access_points']], ['second-ap', 'fictional-ap'])

    def test_no_implicit_inputs_or_output(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/import_mist_radios.py')],
                                cwd=self.base, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('--manifest', result.stderr)
        self.assertFalse(self.output.exists())

    def test_identity_mismatch_fails_before_output(self):
        self.value['archives'][0]['expected_ap_name'] = 'wrong-ap'
        self.save()
        with self.assertRaisesRegex(ValueError, 'identity'):
            radio.import_radios(self.manifest, self.output)
        self.assertFalse(self.output.exists())

    def test_duplicate_paths_names_and_keys_are_rejected(self):
        for extra in ({'path': './snapshot.mhtml', 'expected_ap_name': 'other'},
                      {'path': 'another.mhtml', 'expected_ap_name': 'fictional-ap'}):
            self.value['archives'] = [self.value['archives'][0], extra]
            self.save()
            with self.assertRaisesRegex(ValueError, 'Duplicate'):
                radio.import_radios(self.manifest, self.output)
        self.manifest.write_text('{"review_date":"2026-10-15","archives":[],"archives":[]}')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            radio.import_radios(self.manifest, self.output)
        self.assertFalse(self.output.exists())

    def test_existing_output_and_symlinks_are_rejected(self):
        self.output.mkdir()
        marker = self.output / 'keep'
        marker.write_text('unchanged')
        with self.assertRaises(FileExistsError):
            radio.import_radios(self.manifest, self.output)
        self.assertEqual(marker.read_text(), 'unchanged')
        link = self.base / 'linked.mhtml'
        link.symlink_to(self.input)
        self.value['archives'][0]['path'] = link.name
        self.save()
        with self.assertRaises(OSError):
            radio.import_radios(self.manifest, self.base / 'other-output')
        self.assertFalse((self.base / 'other-output').exists())

    def test_archive_size_is_bounded_before_parsing(self):
        with self.input.open('wb') as handle:
            handle.truncate(radio.MAX_ARCHIVE_BYTES + 1)
        with self.assertRaisesRegex(ValueError, 'bounded'):
            radio.import_radios(self.manifest, self.output)
        self.assertFalse(self.output.exists())

    def test_source_checkout_is_not_an_output_destination(self):
        output = ROOT / 'rejected-radio-output'
        self.assertFalse(output.exists())
        with self.assertRaisesRegex(ValueError, 'outside'):
            radio.import_radios(self.manifest, output)
        self.assertFalse(output.exists())

    def test_inconsistent_radio_is_rejected_even_with_optimization(self):
        self.input.write_bytes(archive(width='40 MHz'))
        result = self.cli('-O')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertNotIn('snapshot.mhtml', result.stderr)
        self.assertFalse(self.output.exists())

    def test_malformed_snapshot_reports_no_private_content(self):
        self.input.write_bytes(b'private-portal-data-that-must-not-appear-in-cli')
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertNotIn('private-portal-data', result.stderr)
        self.assertFalse(self.output.exists())

    def test_unknown_mime_charset_reports_no_traceback_or_private_path(self):
        self.input.write_bytes(archive().replace(b'charset="utf-8"',
                                                b'charset="unknown-private-codec"'))
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertNotIn('Traceback', result.stderr)
        self.assertNotIn(str(self.base), result.stderr)
        self.assertNotIn('unknown-private-codec', result.stderr)
        self.assertFalse(self.output.exists())

    def test_oversized_channel_reports_no_traceback_or_private_path(self):
        # This overflows conversion from the parser's numeric float to an integer.
        self.input.write_bytes(archive().replace(b'<div>36</div>',
                                                b'<div>' + b'9' * 400 + b'</div>'))
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertNotIn('Traceback', result.stderr)
        self.assertNotIn(str(self.base), result.stderr)
        self.assertFalse(self.output.exists())


if __name__ == '__main__':
    unittest.main()
