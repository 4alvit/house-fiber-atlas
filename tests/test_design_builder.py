"""Explicit design assembly, using only independently fictional geometry."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import create_design as builder
import private_io


class DesignTests(unittest.TestCase):
    def setUp(self):
        self.inputs = {name: json.loads((ROOT / f'examples/design-{name}.json').read_text())
                       for name in ('architecture', 'config', 'garage', 'cameras')}
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name).resolve()
        self.paths = []
        for name, value in self.inputs.items():
            path = self.directory / (name + '.json')
            path.write_text(json.dumps(value))
            self.paths.append(path)

    def assemble(self):
        return builder.assemble(*self.inputs.values())

    def test_real_assembly_operations_and_input_immutability(self):
        before = copy.deepcopy(self.inputs)
        result = self.assemble()
        self.assertEqual(self.inputs, before)
        fixed, centroid, meter, camera = result['endpoints']
        self.assertEqual(fixed['floor'], 'upper')
        self.assertEqual((centroid['x'], centroid['y'], centroid['z']), (7, 3, 1.5))
        self.assertEqual(centroid['name'], 'Ceiling sensor: Laboratory B')
        self.assertEqual(meter['routing'], 'fictional-service-conduit')
        self.assertEqual(meter['floor'], 'lower')
        self.assertEqual(camera['power'], 'PoE')
        self.assertEqual(result['garage']['risks'][0], 'Fictional fixture mounting selected')
        self.assertEqual(result['garage']['risks'][1], 'This is not a real building')

    def test_config_and_generated_field_conflicts_rejected(self):
        for mutate in (lambda c: c.update(schema='unknown'),
                       lambda c: c.update(unexpected=True),
                       lambda c: c['design'].update(endpoints=[])):
            with self.subTest(mutate=mutate):
                original = copy.deepcopy(self.inputs['config'])
                mutate(self.inputs['config'])
                with self.assertRaises(ValueError): self.assemble()
                self.inputs['config'] = original

    def test_missing_or_duplicate_garage_selection_rejected(self):
        for scenarios in ([], self.inputs['garage']['scenarios'] * 2):
            with self.subTest(count=len(scenarios)):
                self.inputs['garage']['scenarios'] = scenarios
                with self.assertRaises(ValueError): self.assemble()

    def test_names_must_cover_selected_garage_endpoints(self):
        self.inputs['config']['garage']['endpoint_specs'] = {}
        with self.assertRaisesRegex(ValueError, 'must match'): self.assemble()

    def test_duplicate_endpoint_ids_rejected(self):
        self.inputs['cameras']['cameras'][0]['id'] = 'F1'
        with self.assertRaisesRegex(ValueError, 'unique'): self.assemble()

    def test_nonfinite_geometry_and_invalid_centroid_rejected(self):
        self.inputs['config']['fixed_endpoints'][0]['x'] = float('nan')
        with self.assertRaises(ValueError): self.assemble()
        self.inputs['config']['fixed_endpoints'][0]['x'] = 1
        self.inputs['architecture']['rooms'][1]['polygon'] = [[0,0],[1,1],[0,1],[1,0]]
        with self.assertRaisesRegex(ValueError, 'valid nonempty'): self.assemble()

    def test_ambiguous_risk_transform_rejected(self):
        self.inputs['config']['garage']['risk_replacements']['fixture'] = 'other'
        with self.assertRaisesRegex(ValueError, 'Ambiguous'): self.assemble()

    def test_receipt_binds_exact_inputs_and_output(self):
        out = self.directory / 'output'
        receipt = builder.build(*self.paths, out)
        for name, path in zip(self.inputs, self.paths):
            self.assertEqual(receipt['inputs'][name], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(receipt['outputs']['design.json'], hashlib.sha256((out/'design.json').read_bytes()).hexdigest())
        self.assertEqual(out.stat().st_mode & 0o777, 0o700)
        self.assertTrue(all(p.stat().st_mode & 0o777 == 0o600 for p in out.iterdir()))

    def test_invalid_inputs_never_create_output(self):
        self.paths[1].write_text('{"schema":"bad"}')
        out = self.directory / 'output'
        with self.assertRaises(ValueError): builder.build(*self.paths, out)
        self.assertFalse(out.exists())

    def test_cli_requires_all_inputs_and_does_not_discover_repository_data(self):
        result = subprocess.run([sys.executable, '-B', str(ROOT/'scripts/create_design.py')],
                                cwd=self.directory, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('--architecture', result.stderr)
        self.assertEqual(len(list(self.directory.iterdir())), 4)
        spec = importlib.util.spec_from_file_location('isolated_design_builder', ROOT/'scripts/create_design.py')
        module = importlib.util.module_from_spec(spec)
        with patch.object(Path, 'read_text', side_effect=AssertionError('implicit source read')):
            spec.loader.exec_module(module)

    def test_shared_output_writer_rejects_path_traversal(self):
        for name in ('../escape', '/absolute', '.', '..', 'a/b', 'a\\b'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                private_io.write_outputs(self.directory/'output', {name:b'x'})
        self.assertFalse((self.directory/'output').exists())

    def test_partial_output_is_removed_if_second_write_fails(self):
        original = os.open
        def fail_second(path, flags, *args, **kwargs):
            if path == 'second.json': raise OSError('synthetic write failure')
            return original(path, flags, *args, **kwargs)
        with patch.object(private_io.os, 'open', side_effect=fail_second), \
             patch.object(private_io.os, 'supports_dir_fd', os.supports_dir_fd | {private_io.os.open}):
            with self.assertRaisesRegex(OSError, 'synthetic'):
                private_io.write_outputs(self.directory/'output', {'first.json':b'one','second.json':b'two'})
        self.assertFalse((self.directory/'output').exists())


if __name__ == '__main__':
    unittest.main()
