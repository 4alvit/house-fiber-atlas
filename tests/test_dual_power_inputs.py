"""Fictional electrical scenarios and failures before publishing a private bundle."""
import copy
import importlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import dual_power_inputs as D

FIXTURE = ROOT / 'examples/dual-power'


class DualPowerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.paths = {role: FIXTURE / (role + '.json') for role in ('design', 'power', 'context')}

    def tearDown(self):
        self.temporary.cleanup()

    def manifest(self, kind='regular'):
        paths = {'geometry': FIXTURE / (kind + '-geometry.json'),
                 'expected': FIXTURE / (kind + '-expected.json'), **self.paths}
        value = {'schema': 'house-fiber-atlas.dual-power-inputs.v1', 'command': kind,
                 'inputs': {role: {'path': str(p), 'sha256': D.digest(p.read_bytes())}
                            for role, p in paths.items()}}
        p = self.root / (kind + '-inputs.json')
        p.write_text(json.dumps(value))
        return p, D.digest(p.read_bytes())

    def execute(self, kind='regular', output=None, build=None):
        p, pin = self.manifest(kind)
        name = 'calculate_dual_power' if kind == 'regular' else 'calculate_dual_balanced_power'
        return D.execute(kind, build or importlib.import_module(name).main, p, pin, output or self.root / kind)

    def test_two_fictional_studies_and_independent_conservation(self):
        for kind in ('regular', 'balanced'):
            with self.subTest(kind=kind):
                receipt = self.execute(kind)
                output = self.root / kind
                result = json.loads((output / D.output_names(kind)[0]).read_text())
                self.assertEqual(len(receipt['output_sha256']), 8)
                self.assertEqual(len(result['scenarios']), 48)
                self.assertEqual(len(result['energy_combined']), 24)
                self.assertEqual([r['one_way_design_m'] for r in result['baselines']], [4, 5])
                self.assertTrue(all(len(g['unbudgeted_endpoint_ids']) == 3 for g in result['groupings']))
                for row in result['scenarios']:
                    watts = 21 + 3 * 30 + 6 * row['camera_pse_scenario_w']
                    length = 4 if row['switch_id'] == 'switch-0' else 5
                    resistance = 2 * length * .005 * (1 + .004 * (row['temperature_c'] - 20)) + .01
                    voltage = (row['source_voltage_v'] + math.sqrt(row['source_voltage_v'] ** 2 - 4 * resistance * watts)) / 2
                    self.assertAlmostEqual(row['switch_voltage_v'], voltage)
                    self.assertAlmostEqual(row['current_a'], watts / voltage)
                    self.assertAlmostEqual(row['battery_power_w'], watts + resistance * (watts / voltage) ** 2)
                    self.assertIsNone(row['unbudgeted_power_w'])
                self.assertEqual(output.stat().st_mode & 0o777, 0o700)
                self.assertTrue(all(p.stat().st_mode & 0o777 == 0o600 for p in output.rglob('*') if p.is_file()))

    def test_bad_pin_missing_role_duplicate_and_nonfinite_json(self):
        p, pin = self.manifest()
        with self.assertRaises(ValueError):
            D.load_inputs('regular', p, '0' * 64)
        value = json.loads(p.read_text()); del value['inputs']['expected']
        for raw in (json.dumps(value), '{"schema":1,"schema":2}', '{"schema":NaN}'):
            p.write_text(raw)
            with self.assertRaises(ValueError):
                D.load_inputs('regular', p, D.digest(p.read_bytes()))

    def test_bad_shapes_geometry_and_expectations_never_call_calculation(self):
        mutations = [
            ('design', lambda x: x['endpoints'].pop()),
            ('design', lambda x: x['endpoints'][0].update(id=x['endpoints'][1]['id'])),
            ('geometry', lambda x: x['pairs'][0]['switches'][0]['endpoint_ids'].append('unexpected')),
            ('geometry', lambda x: x['pairs'][0]['dc_feeders'][0].update(one_way_design_m=0)),
            ('geometry', lambda x: x['pairs'][0]['dc_feeders'][0].update(route_xyz=[[0, 0]])),
            ('geometry', lambda x: x['pairs'].extend(copy.deepcopy(x['pairs']) * 32)),
            ('power', lambda x: x['resistance'].update(temperature_coefficient_per_c=-1)),
            ('context', lambda x: x.update(source_voltages_v=[True, 50, 52, 54])),
            ('context', lambda x: x.update(source_voltages_v=[48, 48, 52, 54])),
            ('context', lambda x: x.update(total_network_switch_count=True)),
            ('expected', lambda x: x['values']['plans'][0]['feeders'][0].update(one_way_design_m=99)),
        ]
        for index, (role, mutate) in enumerate(mutations):
            with self.subTest(index=index):
                original = FIXTURE / (('regular-' if role in ('geometry', 'expected') else '') + role + '.json')
                value = json.loads(original.read_text()); mutate(value)
                changed = self.root / 'changed.json'; changed.write_text(json.dumps(value))
                self.paths[role] = changed
                with patch('calculate_dual_power.main') as build, self.assertRaises((ValueError, TypeError)):
                    self.execute(output=self.root / ('bad-' + str(index)), build=build)
                build.assert_not_called()
                self.assertFalse((self.root / ('bad-' + str(index))).exists())
                self.paths.pop(role)
                if role in ('design', 'power', 'context'):
                    self.paths[role] = original

    def test_symlink_changed_input_and_frozen_read_bytes(self):
        source = self.root / 'design.json'; source.write_bytes(self.paths['design'].read_bytes())
        self.paths['design'] = source
        p, pin = self.manifest()
        source.write_bytes(source.read_bytes() + b' ')
        with self.assertRaises(ValueError):
            D.load_inputs('regular', p, pin)
        link = self.root / 'link.json'; link.symlink_to(source)
        self.paths['design'] = link
        p, pin = self.manifest()
        with self.assertRaises(OSError):
            D.load_inputs('regular', p, pin)
        self.paths['design'] = source
        from calculate_dual_power import main
        def after_snapshot(root, context):
            source.write_text('changed after frozen read')
            main(root, context)
        self.execute(build=after_snapshot)

    def test_exclusive_output_source_change_and_partial_build_failure(self):
        existing = self.root / 'existing'; existing.mkdir(); (existing / 'sentinel').write_text('keep')
        with self.assertRaises(FileExistsError):
            self.execute(output=existing)
        self.assertEqual((existing / 'sentinel').read_text(), 'keep')
        original = D.source_snapshot; calls = [0]
        def changed():
            value = original(); calls[0] += 1
            if calls[0] == 2:
                value['calculate_dual_power.py'] += b'change'
            return value
        with patch.object(D, 'source_snapshot', changed), self.assertRaises(ValueError):
            self.execute(output=self.root / 'changed-source')
        self.assertFalse((self.root / 'changed-source').exists())
        def failure(root, context):
            (root / 'data/dual-power-results.json').write_text('partial')
            raise ValueError('private detail')
        with self.assertRaises(ValueError):
            self.execute(output=self.root / 'partial', build=failure)
        self.assertFalse((self.root / 'partial').exists())

    def test_cli_optimization_malformed_input_and_no_private_diagnostics(self):
        p, pin = self.manifest()
        for flags in (['-O'], []):
            if not flags:
                source = self.root / 'private-marker.json'; source.write_text('private-marker-invalid-json')
                self.paths['design'] = source; p, pin = self.manifest()
            command = [sys.executable, '-B', *flags, str(ROOT / 'scripts/calculate_dual_power.py'),
                       '--inputs', str(p), '--inputs-sha256', pin, '--output', str(self.root / 'cli-output')]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, '')
            self.assertNotIn('private-marker', result.stderr)
            self.assertNotIn('Traceback', result.stderr)
            self.assertFalse((self.root / 'cli-output').exists())


if __name__ == '__main__':
    unittest.main()
