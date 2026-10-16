"""Fictional geometry proves input, plot and private bundle boundaries offline."""
import copy
import hashlib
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
import thermal_layout_inputs as layout
import thermal_bundle


class LayoutInputTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.values = {role: json.loads((ROOT / 'examples/thermal-layout' / (role + '.json')).read_text())
                       for role in layout.ROLES}
        self.manifest_path = self.base / 'inputs.json'
        self.save()

    def save(self):
        self.manifest = {'schema': 'house-fiber-atlas.thermal-layout-inputs.v1', 'inputs': {}}
        for role, value in self.values.items():
            path = self.base / (role + '.json')
            path.write_text(json.dumps(value))
            self.manifest['inputs'][role] = {'path': str(path), 'sha256': layout.digest(path.read_bytes())}
        self.save_manifest()

    def save_manifest(self):
        self.manifest_path.write_text(json.dumps(self.manifest))
        self.pin = layout.digest(self.manifest_path.read_bytes())

    def load(self):
        return layout.load_inputs(self.manifest_path, self.pin)

    def test_each_role_digest_and_exact_manifest_before_computation(self):
        good = copy.deepcopy(self.manifest)
        for role in layout.ROLES:
            for change in ('missing', 'digest', 'extra'):
                self.manifest = copy.deepcopy(good)
                if change == 'missing': del self.manifest['inputs'][role]
                elif change == 'digest': self.manifest['inputs'][role]['sha256'] = '0' * 64
                else: self.manifest['inputs'][role]['code'] = 'never execute'
                self.save_manifest()
                build = Mock()
                with self.assertRaises(ValueError):
                    layout.execute(build, self.manifest_path, self.pin, self.base / 'output')
                build.assert_not_called()
                self.assertFalse((self.base / 'output').exists())

    def test_geometry_and_consumed_identity_constraints(self):
        good = copy.deepcopy(self.values)
        def fail(change):
            self.values = copy.deepcopy(good)
            change(self.values)
            self.save()
            with self.assertRaises((ValueError, KeyError)):
                self.load()
        fail(lambda v: v['context']['heater'].__setitem__(0, float('nan')))
        fail(lambda v: v['context']['heater'].__setitem__(0, True))
        fail(lambda v: v['context'].__setitem__('loop_a', [[0, 0]] * 257))
        fail(lambda v: v['context']['loop_a'][1].__setitem__(0, 9))
        fail(lambda v: v['context'].__setitem__('dining_room', 'missing'))
        fail(lambda v: v['context'].__setitem__('living_room', 'room_a'))
        fail(lambda v: v['architecture']['rooms'].append(v['architecture']['rooms'][0]))
        fail(lambda v: v['architecture']['rooms'][0].__setitem__('polygon', [[0, 0]]))
        fail(lambda v: v['inventory']['items'][0].__setitem__('position_m', []))
        fail(lambda v: v['placement']['selected'].__setitem__('assignment', {'a': 'radio_a', 'b': 'radio_a'}))
        fail(lambda v: v['context']['source_labels'].__setitem__('design', 'fictional/architecture.json'))
        fail(lambda v: v['context'].__setitem__('unused', 'forbidden'))

    def test_duplicate_depth_size_and_nonfinite_fail_closed(self):
        entry = self.manifest['inputs']['context']
        for raw in (b'{"a":1,"a":2}', b'[' * 2000 + b']' * 2000,
                    b' ' * (8 * 1024 * 1024 + 1), b'{"a":1e999}'):
            Path(entry['path']).write_bytes(raw)
            entry['sha256'] = layout.digest(raw)
            self.save_manifest()
            with self.assertRaises((ValueError, RecursionError)):
                self.load()
        self.save()
        for raw in (b'{"schema":1,"schema":2}', b' ' * 65537):
            self.manifest_path.write_bytes(raw); self.pin = layout.digest(raw)
            with self.assertRaises(ValueError): self.load()

    def test_symlink_and_nonregular_inputs(self):
        original = self.manifest['inputs']['context']['path']
        alias = self.base / 'alias.json'; alias.symlink_to(original)
        parent = self.base / 'alias-directory'; parent.symlink_to(self.base, target_is_directory=True)
        fifo = self.base / 'fifo'; os.mkfifo(fifo)
        for path in (alias, parent / 'context.json', fifo, self.base):
            self.manifest['inputs']['context']['path'] = str(path)
            self.save_manifest()
            with self.assertRaises((OSError, ValueError)): self.load()

    def test_frozen_read_bytes_do_not_reread_replaced_input(self):
        expected = copy.deepcopy(self.values['context'])
        actual = layout.read_regular
        target = self.manifest['inputs']['context']['path']
        def replace_after_read(path, limit):
            raw = actual(path, limit)
            if str(path) == target:
                Path(path).write_bytes(b'not the consumed context')
            return raw
        with patch.object(layout, 'read_regular', side_effect=replace_after_read):
            values, hashes = self.load()
        self.assertEqual(values['context'], expected)
        self.assertEqual(hashes['context'], self.manifest['inputs']['context']['sha256'])

    def test_private_hierarchy_existing_paths_and_partial_failure(self):
        files = {'data/a.json': b'{}', 'figures/a.svg': b'<svg/>'}
        output = self.base / 'bundle'
        thermal_bundle.write_bundle(output, files, tuple(files))
        self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o700)
        for path in output.rglob('*'):
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o700 if path.is_dir() else 0o600)
        with self.assertRaises(FileExistsError): thermal_bundle.write_bundle(output, files, tuple(files))
        alias = self.base / 'out-alias'; alias.symlink_to(output, target_is_directory=True)
        with self.assertRaises(OSError): thermal_bundle.write_bundle(alias / 'new', files, tuple(files))
        with self.assertRaises(ValueError): thermal_bundle.write_bundle(ROOT / 'forbidden-output', files, tuple(files))
        self.assertFalse((ROOT / 'forbidden-output').exists())
        for name in ('../escape', '/absolute', 'a//b', 'a/./b', 'a\\b'):
            with self.assertRaises(ValueError): thermal_bundle.write_bundle(self.base / 'bad', {name: b''}, (name,))
        actual_open = thermal_bundle.os.open
        for failed_name in ('a.svg', 'figures', 'interrupted'):
            def interrupted(path, *args, **kwargs):
                if path == failed_name: raise OSError('simulated interrupted write')
                return actual_open(path, *args, **kwargs)
            with patch.object(thermal_bundle.os, 'open', side_effect=interrupted):
                with patch.object(os, 'supports_dir_fd', os.supports_dir_fd | {thermal_bundle.os.open}):
                    with self.assertRaises(OSError): thermal_bundle.write_bundle(self.base / 'interrupted', files, tuple(files))
            self.assertFalse((self.base / 'interrupted').exists())

    def test_cli_fictional_geometry_receipt_and_optimized_refusal(self):
        args = [str(ROOT / 'scripts/render_thermal_layout.py'), '--inputs', str(self.manifest_path),
                '--inputs-sha256', self.pin, '--output', str(self.base / 'rendered')]
        result = subprocess.run([sys.executable, '-B', *args], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads((self.base / 'rendered/data/thermal-layout.json').read_text())
        self.assertEqual(report['heater_floor_point_xyz_m'], [5, -2, 8])
        self.assertEqual(report['partition_riser_candidate']['wall_centerline_z_m'], 2)
        self.assertEqual([x['angular_centerline_m'] for x in report['loops']], [50, 50])
        receipt = json.loads((self.base / 'rendered/thermal-layout-execution.json').read_text())
        for name, digest in receipt['output_sha256'].items():
            self.assertEqual(layout.digest((self.base / 'rendered' / name).read_bytes()), digest)
        denied = subprocess.run([sys.executable, '-O', *args[:-1], str(self.base / 'optimized')], capture_output=True)
        self.assertNotEqual(denied.returncode, 0)
        self.assertEqual(denied.stdout, b'')
        self.assertNotIn(b'Traceback', denied.stderr)
        self.assertFalse((self.base / 'optimized').exists())

    def test_cli_missing_and_invalid_inputs_do_not_reveal_private_path(self):
        script = str(ROOT / 'scripts/render_thermal_layout.py')
        missing = subprocess.run([sys.executable, '-B', script], capture_output=True)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn(b'--inputs', missing.stderr)
        invalid = subprocess.run([sys.executable, '-B', script, '--inputs', str(self.manifest_path),
                                  '--inputs-sha256', '0' * 64, '--output', str(self.base / 'output')], capture_output=True)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertEqual(invalid.stdout, b'')
        self.assertNotIn(str(self.base).encode(), invalid.stderr)
        self.assertNotIn(b'Traceback', invalid.stderr)

    def test_source_change_does_not_publish_a_bundle(self):
        build = Mock(return_value={name: b'fresh synthetic bytes' for name in layout.OUTPUTS})
        with patch.object(layout, 'source_hashes', side_effect=[{'source': 'before'}, {'source': 'after'}]):
            with self.assertRaises(ValueError):
                layout.execute(build, self.manifest_path, self.pin, self.base / 'output')
        build.assert_called_once()
        self.assertFalse((self.base / 'output').exists())

    def test_required_presentation_context_before_plotting(self):
        keys = ('common_route_mode', 'partition_route_description', 'inlet_mixing_description',
                'partition_label', 'partition_cavity_description', 'inlet_mixing_label',
                'source_reference', 'heater_inlet_label', 'heater_inlet_detail',
                'relief_device_description')
        original = copy.deepcopy(self.values)
        for key in keys:
            for bad in (None, '', 17, 'x' * 4097, 'bad\x00text'):
                with self.subTest(key=key, bad_type=type(bad).__name__):
                    self.values = copy.deepcopy(original)
                    if bad is None:
                        del self.values['context'][key]
                    else:
                        self.values['context'][key] = bad
                    self.save()
                    build = Mock()
                    with self.assertRaises(ValueError):
                        layout.execute(build, self.manifest_path, self.pin, self.base / 'missing-context')
                    build.assert_not_called()
                    self.assertFalse((self.base / 'missing-context').exists())
        for bad in ('UpperCase', 'with space', 'with\nnewline', 'x' * 129):
            self.values = copy.deepcopy(original)
            self.values['context']['common_route_mode'] = bad
            self.save()
            with self.assertRaises(ValueError): self.load()
        self.values = copy.deepcopy(original)
        self.values['context']['schema'] = 'house-fiber-atlas.thermal-layout-context.v1'
        self.save()
        with self.assertRaises(ValueError): self.load()

    def test_presentation_values_remain_data_in_real_output(self):
        import xml.etree.ElementTree as ET
        self.values['context']['partition_label'] = 'Example "<&>" {not_code}'
        self.values['context']['heater_inlet_label'] = 'Example inlet Ω'
        self.values['context']['common_route_mode'] = 'independent_example_route'
        self.save()
        from render_thermal_layout import build
        layout.execute(build, self.manifest_path, self.pin, self.base / 'presentation')
        report = json.loads((self.base / 'presentation/data/thermal-layout.json').read_text())
        self.assertEqual(report['common_route_mode'], 'independent_example_route')
        self.assertEqual(report['flow_sequence'][-1], 'Example inlet Ω')
        self.assertEqual(report['heater_floor_point_xyz_m'], self.values['context']['heater'])
        self.assertEqual([x['planning_cut_m'] for x in report['loops']], [57, 57])
        svg = ET.parse(self.base / 'presentation/thermal-figures/24-thermal-routing.svg')
        content = ''.join(svg.getroot().itertext())
        self.assertIn('Example "<&>" {not_code}', content)
        self.assertIn('Example inlet Ω stays the endpoint', content)


if __name__ == '__main__': unittest.main()
