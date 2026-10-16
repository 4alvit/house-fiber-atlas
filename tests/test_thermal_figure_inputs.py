"""Independently synthetic model records exercise all six illustration commands."""
import copy
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import thermal_figure_inputs as figures


def fictional_inputs(kind):
    if kind == 'attic_hydronic_figures':
        return {'context': {'winter_caption': 'Invented climate note for an offline illustration test.'},
                'model': {'reference_day': {key: .2 for key in (
                    'active_heat_loss_kwh', 'buffer_heat_remaining_kwh', 'draw_heat_loss_kwh',
                    'hold_heat_loss_kwh', 'loop_heat_stranded_at_stop_kwh',
                    'net_electric_saving_kwh_at_cop3', 'useful_potable_heat_kwh')},
                    'reference_thermal_cold': {'heat_w': 700}, 'reference_thermal_warm': {'heat_w': 300},
                    'reference_day_trace': [{'elapsed_h': 1, 'buffer_c': 22, 'stage': 'charge'},
                                            {'elapsed_h': 8, 'buffer_c': 25, 'stage': 'draw', 'potable_outlet_c': 24}]}}
    if kind == 'direct_preheat':
        return {'layout': {'circuit_type': 'direct_potable_mains_preheat', 'common_one_way_geometry_m': 7},
                'context': {'geometry_caption': 'Fictional routing: not a real household or measured geometry.'}}
    if kind in ('preheat_improvements', 'collector_improvements'):
        ids = ('base', 'compact', 'split', 'slim', 'slim140', 'surface')
        model = {'steady': [{'design_id': key, 'flow_lpm': 8, 'steady_heat_w': 100 + i * 80,
                             'total_water_l': 10 + i} for i, key in enumerate(ids)],
                 'transient': [{'design_id': key, 'schedule_id': schedule, 'attic_peak_c': 45,
                                'delivered_signed_heat_kwh': .1 + i * .02,
                                'draw_trace': [{'cumulative_l': 0, 'outlet_c': 30},
                                               {'cumulative_l': 25, 'outlet_c': 22}]}
                               for i, key in enumerate(('base', 'compact', 'surface'))
                               for schedule in ('morning', 'sun', 'evening', 'distributed')]}
        value = {'model': model}
        if kind == 'collector_improvements':
            value['layout'] = {'partition_riser_candidate': {'attic_xyz_m': [0, 3, 0]},
                               'manifold_xyz_m': [3, 3, 4], 'common_pair_geometry_m': 20}
        return value
    if kind == 'parallel_preheat':
        ids = ('two50', 'four50', 'six50', 'eight50')
        return {'model': {'designs': [{'id': key, 'name': 'Fictional ' + key} for key in ids],
                          'steady': [{'design_id': key, 'flow_lpm': 8, 'active_water_l': 10 + i * 10}
                                     for i, key in enumerate(ids)],
                          'transient': [{'design_id': key, 'schedule_id': 'sun', 'attic_peak_c': 45,
                                         'draw_trace': [{'cumulative_l': 0, 'outlet_c': 32},
                                                        {'cumulative_l': 50 + i * 10, 'outlet_c': 21}]}
                                        for i, key in enumerate(ids)]}}
    if kind == 'water_options':
        return {'model': {'buffer_cases': [{'buffer_l': 100, 'useful_potable_heat_kwh': .5,
                                            'net_electric_saving_kwh_at_cop3': .1}]}}
    raise AssertionError(kind)


class FigureInputTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()

    def save(self, kind, values=None):
        values = fictional_inputs(kind) if values is None else values
        manifest = {'schema': 'house-fiber-atlas.thermal-figure-inputs.v1', 'figure': kind, 'inputs': {}}
        for role, value in values.items():
            p = self.base / (kind + '-' + role + '.json')
            p.write_text(json.dumps(value))
            manifest['inputs'][role] = {'path': str(p), 'sha256': figures.digest(p.read_bytes())}
        path = self.base / (kind + '-inputs.json')
        path.write_text(json.dumps(manifest))
        return path, figures.digest(path.read_bytes()), manifest

    def test_all_six_synthetic_renderers_and_exact_output_inventory(self):
        for kind, (_, stems) in figures.FIGURES.items():
            with self.subTest(kind=kind):
                path, pin, _ = self.save(kind)
                output = self.base / kind
                result = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / f'render_{kind}.py'),
                                         '--inputs', str(path), '--inputs-sha256', pin, '--output', str(output)],
                                        capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                expected = {f'thermal-figures/{stem}.{ext}' for stem in stems for ext in ('svg', 'png')}
                actual = {str(p.relative_to(output)) for p in output.rglob('*') if p.is_file()}
                self.assertEqual(actual, expected | {figures.RECEIPT})
                receipt = json.loads((output / figures.RECEIPT).read_text())
                for name in expected:
                    self.assertEqual(figures.digest((output / name).read_bytes()), receipt['output_sha256'][name])
                    self.assertEqual(stat.S_IMODE((output / name).stat().st_mode), 0o600)
                self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o700)

    def test_each_required_role_and_digest_rejected_before_build(self):
        for kind, (roles, _) in figures.FIGURES.items():
            for role in roles:
                for error in ('missing', 'digest'):
                    path, _, manifest = self.save(kind)
                    if error == 'missing': del manifest['inputs'][role]
                    else: manifest['inputs'][role]['sha256'] = '0' * 64
                    path.write_text(json.dumps(manifest))
                    build = Mock()
                    with self.assertRaises(ValueError):
                        figures.execute(kind, build, path, figures.digest(path.read_bytes()), self.base / 'output')
                    build.assert_not_called()
                    self.assertFalse((self.base / 'output').exists())

    def test_malformed_consumed_fields_and_ambiguous_selectors(self):
        cases = []
        for kind in figures.FIGURES:
            value = fictional_inputs(kind)
            if kind == 'attic_hydronic_figures': value['model']['reference_day_trace'][1]['potable_outlet_c'] = True
            elif kind == 'direct_preheat': value['layout']['common_one_way_geometry_m'] = float('nan')
            elif kind == 'preheat_improvements': value['model']['transient'][1]['draw_trace'] = []
            elif kind == 'collector_improvements': value['layout']['manifold_xyz_m'] = [1, 2]
            elif kind == 'parallel_preheat': value['model']['designs'].append(value['model']['designs'][0])
            else: value['model']['buffer_cases'][0]['net_electric_saving_kwh_at_cop3'] = {}
            cases.append((kind, value))
        kind = 'preheat_improvements'
        duplicate = fictional_inputs(kind); duplicate['model']['steady'].append(copy.deepcopy(duplicate['model']['steady'][0]))
        missing = fictional_inputs(kind); missing['model']['steady'].pop()
        huge = fictional_inputs(kind); huge['model']['transient'][1]['draw_trace'] *= 5001
        cases.extend([(kind, duplicate), (kind, missing), (kind, huge)])
        for kind, value in cases:
            with self.subTest(kind=kind):
                path, pin, _ = self.save(kind, value)
                build = Mock()
                with self.assertRaises((ValueError, KeyError)):
                    figures.execute(kind, build, path, pin, self.base / 'bad')
                build.assert_not_called()

    def test_json_limits_symlinks_and_command_binding(self):
        kind = 'direct_preheat'
        for raw in (b'{"a":1,"a":2}', b'[' * 2000 + b']' * 2000, b' ' * (16 * 1024 * 1024 + 1)):
            path, _, manifest = self.save(kind)
            entry = manifest['inputs']['context']; Path(entry['path']).write_bytes(raw)
            entry['sha256'] = figures.digest(raw); path.write_text(json.dumps(manifest))
            with self.assertRaises((ValueError, RecursionError)):
                figures.load_inputs(kind, path, figures.digest(path.read_bytes()))
        path, pin, manifest = self.save(kind)
        with self.assertRaises(ValueError): figures.load_inputs('water_options', path, pin)
        alias = self.base / 'alias'; alias.symlink_to(self.base, target_is_directory=True)
        manifest['inputs']['context']['path'] = str(alias / Path(manifest['inputs']['context']['path']).name)
        path.write_text(json.dumps(manifest))
        with self.assertRaises(OSError): figures.load_inputs(kind, path, figures.digest(path.read_bytes()))

    def test_consumed_snapshot_remains_bound_after_path_replacement(self):
        kind = 'direct_preheat'; path, pin, manifest = self.save(kind)
        target = manifest['inputs']['context']['path']; original = figures.read_regular
        def replace(name, limit):
            data = original(name, limit)
            if str(name) == target: Path(name).write_bytes(b'changed')
            return data
        with patch.object(figures, 'read_regular', side_effect=replace):
            values, hashes = figures.load_inputs(kind, path, pin)
        self.assertEqual(values['context'], fictional_inputs(kind)['context'])
        self.assertEqual(hashes['context'], manifest['inputs']['context']['sha256'])

    def test_incomplete_duplicate_and_unexpected_outputs_never_publish(self):
        kind = 'direct_preheat'; path, pin, _ = self.save(kind)
        class Picture:
            def savefig(self, buffer, **kwargs): buffer.write(b'<svg/>')
        picture = Picture()
        name = 'thermal-figures/30-direct-potable-preheat.svg'
        def duplicate(inputs, save): save(picture, name); save(picture, name)
        def unknown(inputs, save): save(picture, '../escape.svg')
        for build in (lambda inputs, save: None, duplicate, unknown):
            with self.assertRaises(ValueError): figures.execute(kind, build, path, pin, self.base / 'output')
            self.assertFalse((self.base / 'output').exists())

    def test_source_change_and_optimized_cli_fail_without_private_output(self):
        kind = 'direct_preheat'; path, pin, _ = self.save(kind)
        with patch.object(figures, 'source_hashes', side_effect=[{'a': 'old'}, {'a': 'new'}]):
            with self.assertRaises(ValueError): figures.execute(kind, lambda inputs, save: None, path, pin, self.base / 'output')
        result = subprocess.run([sys.executable, '-O', str(ROOT / 'scripts/render_direct_preheat.py'),
                                 '--inputs', str(path), '--inputs-sha256', pin, '--output', str(self.base / 'output')],
                                capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b'')
        self.assertNotIn(str(self.base).encode(), result.stderr)
        self.assertNotIn(b'Traceback', result.stderr)
        self.assertFalse((self.base / 'output').exists())


if __name__ == '__main__': unittest.main()
