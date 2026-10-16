"""Explicit power input/output boundaries using independent fictional data."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import calculate_power as power


class PowerInputsTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.design = ROOT / 'examples/power-design.json'
        self.routes = ROOT / 'examples/power-routes.json'
        self.output = self.base / 'output'

    def test_fictional_calculation_and_receipt(self):
        receipt = power.run_power(self.design, self.routes, self.output)
        self.assertEqual(receipt['rows'], {'baselines': 1, 'scenarios': 8, 'curve': 8,
                                         'energy_examples': 2, 'voltage_windows': 4})
        result = json.loads((self.output / 'power-results.json').read_text())
        self.assertEqual(result['baselines'][0]['one_way_design_m'], 10)
        self.assertEqual(result['baselines'][0]['conductor_total_m'], 20)
        self.assertAlmostEqual(result['scenarios'][0]['cable_loop_resistance_ohm'], .2)
        self.assertAlmostEqual(result['scenarios'][0]['loop_resistance_ohm'], .22)
        for key, path in [('design', self.design), ('routes', self.routes)]:
            self.assertEqual(receipt['inputs'][key], hashlib.sha256(path.read_bytes()).hexdigest())
        for name, digest in receipt['outputs'].items():
            self.assertEqual(hashlib.sha256((self.output / name).read_bytes()).hexdigest(), digest)
        self.assertEqual(self.output.stat().st_mode & 0o777, 0o700)
        self.assertTrue(all(path.stat().st_mode & 0o777 == 0o600 for path in self.output.iterdir()))

    def test_preserves_existing_csv_serialization(self):
        result = power.calculate(json.loads(self.design.read_text()), json.loads(self.routes.read_text()))
        for key in ('baselines', 'scenarios', 'curve', 'energy_examples', 'voltage_windows'):
            path = self.base / (key + '.csv')
            power.csv_write(path, result[key])
            self.assertEqual(power.csv_bytes(result[key]), path.read_bytes())

    def test_no_implicit_input_or_output(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/calculate_power.py')],
                                cwd=self.base, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('--design', result.stderr)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_cli_works_from_another_directory(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/calculate_power.py'),
                                 '--design', str(self.design), '--routes', str(self.routes),
                                 '--output', str(self.output)], cwd=self.base,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['scenarios'], 8)

    def test_rejects_existing_output_and_symbolic_input(self):
        self.output.mkdir()
        marker = self.output / 'keep'
        marker.write_text('untouched')
        with self.assertRaises(FileExistsError):
            power.run_power(self.design, self.routes, self.output)
        self.assertEqual(marker.read_text(), 'untouched')
        link = self.base / 'design-link.json'
        link.symlink_to(self.design)
        with self.assertRaises(OSError):
            power.run_power(link, self.routes, self.base / 'rejected')
        self.assertFalse((self.base / 'rejected').exists())

    def test_rejects_invalid_or_excessive_curves_before_writes(self):
        original = json.loads(self.design.read_text())
        for value in (0, -1, 1e-12, True, float('inf')):
            with self.subTest(step=value):
                design = copy.deepcopy(original)
                design['curve']['step_v'] = value
                path = self.base / 'invalid.json'
                path.write_text(json.dumps(design))
                with self.assertRaises((ValueError, TypeError)):
                    power.run_power(path, self.routes, self.output)
                self.assertFalse(self.output.exists())

    def test_rejects_excessive_cartesian_scenarios_before_writes(self):
        design = json.loads(self.design.read_text())
        design['scenarios'] = {'temperatures_c': [20] * 100,
                               'source_voltages_v': [24] * 100,
                               'switch_loads_w': [5] * 100}
        path = self.base / 'large-scenarios.json'
        path.write_text(json.dumps(design))
        with self.assertRaisesRegex(ValueError, 'expansion'):
            power.run_power(path, self.routes, self.output)
        self.assertFalse(self.output.exists())

    def test_invalid_json_is_not_published(self):
        for content in ('{"scenarios": {}, "scenarios": {}}', '{"huge": 1e9999}'):
            with self.subTest(content=content):
                path = self.base / 'invalid.json'
                path.write_text(content)
                with self.assertRaises(ValueError):
                    power.run_power(path, self.routes, self.output)
                self.assertFalse(self.output.exists())

    def test_input_size_bound_precedes_read(self):
        path = self.base / 'oversized.json'
        with path.open('wb') as handle:
            handle.truncate(power.MAX_INPUT_BYTES + 1)
        with self.assertRaisesRegex(ValueError, 'bounded'):
            power.run_power(path, self.routes, self.output)
        self.assertFalse(self.output.exists())


if __name__ == '__main__':
    unittest.main()
