"""Offline context, failure and output contracts; no household inputs required."""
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
import private_io
import thermal_inputs as thermal


class ThermalInputTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.context = json.loads((ROOT / 'examples/thermal-context.example.json').read_text())
        self.path = self.base / 'context.json'
        self.save(self.context)

    def save(self, value=None, raw=None):
        self.raw = raw if raw is not None else json.dumps(value).encode()
        self.path.write_bytes(self.raw)
        self.pin = hashlib.sha256(self.raw).hexdigest()

    def run_analysis(self, build=None, **kwargs):
        return thermal.analyze(build or (lambda context: ('report.json', {'known': context['attic']['known']},
                                                          {'rows.csv': b'a,b\n1,2\n'})),
                               'synthetic.py', kwargs.get('path', self.path),
                               kwargs.get('pin', self.pin), kwargs.get('output', self.base / 'output'))

    def test_schema_rejects_malformed_inputs_before_computation(self):
        bad = []
        for value in (float('nan'), float('inf'), 1e309, -1, True, {}, '12'):
            context = copy.deepcopy(self.context)
            context['attic']['known']['battery_capacity_reported_kwh'] = value
            bad.append(context)
        for change in ('missing', 'extra', 'expanded', 'long-text', 'control', 'wrong-type'):
            context = copy.deepcopy(self.context)
            if change == 'missing': del context['direct']['hygiene']
            if change == 'extra': context['direct']['unused'] = 'ignored?'
            if change == 'expanded': context['scenario_grid'] = list(range(1000))
            if change == 'long-text': context['direct']['hygiene'] = 'x' * 4097
            if change == 'control': context['direct']['hygiene'] = '\x00'
            if change == 'wrong-type': context['direct']['owner_water_use_context'] = []
            bad.append(context)
        for context in bad:
            with self.subTest(index=bad.index(context)):
                self.save(context)
                build = Mock(side_effect=AssertionError('must not compute'))
                with self.assertRaises((ValueError, OverflowError)):
                    self.run_analysis(build)
                build.assert_not_called()
                self.assertFalse((self.base / 'output').exists())

    def test_invalid_json_size_duplicate_keys_depth_and_pin(self):
        for raw in (b'{"schema":1,"schema":2}', b'[' * 2000 + b']' * 2000,
                    b' ' * (thermal.MAX_CONTEXT_BYTES + 1), b'{"number":1e309}'):
            self.save(raw=raw)
            with self.assertRaises((ValueError, RecursionError)):
                self.run_analysis()
        self.save(self.context)
        for pin in ('', '0' * 64, 'g' * 64):
            with self.assertRaises(ValueError): self.run_analysis(pin=pin)
        self.assertFalse((self.base / 'output').exists())

    def test_symlink_parent_leaf_and_nonregular_input_rejected(self):
        leaf = self.base / 'link.json'; leaf.symlink_to(self.path)
        real = self.base / 'real'; real.mkdir(); (real / 'context.json').write_bytes(self.raw)
        parent = self.base / 'parent'; parent.symlink_to(real, target_is_directory=True)
        fifo = self.base / 'pipe'; os.mkfifo(fifo)
        for path in (leaf, parent / 'context.json', real, fifo):
            with self.subTest(path=path.name), self.assertRaises((OSError, ValueError)):
                self.run_analysis(path=path)
        self.assertFalse((self.base / 'output').exists())

    def test_consumed_snapshot_is_pinned_even_if_path_changes(self):
        original_read = thermal.read_regular
        consumed = self.raw
        def reader(path, limit):
            result = original_read(path, limit)
            if path == self.path:
                self.path.write_bytes(b'{"changed":true}')
            return result
        with patch.object(thermal, 'read_regular', side_effect=reader):
            receipt = self.run_analysis()
        self.assertEqual(receipt['context_sha256'], hashlib.sha256(consumed).hexdigest())
        report = json.loads((self.base / 'output/report.json').read_text())
        self.assertEqual(report['known'], self.context['attic']['known'])

    def test_private_outputs_receipt_and_existing_destination(self):
        receipt = self.run_analysis()
        output = self.base / 'output'
        self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o700)
        for path in output.iterdir():
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        for name, digest in receipt['output_sha256'].items():
            self.assertEqual(hashlib.sha256((output / name).read_bytes()).hexdigest(), digest)
        before = {p.name: p.read_bytes() for p in output.iterdir()}
        with self.assertRaises(FileExistsError): self.run_analysis()
        self.assertEqual(before, {p.name: p.read_bytes() for p in output.iterdir()})
        with self.assertRaises(ValueError): self.run_analysis(output=ROOT / 'must-not-create')
        self.assertFalse((ROOT / 'must-not-create').exists())
        alias = self.base / 'alias'; alias.symlink_to(output, target_is_directory=True)
        with self.assertRaises((ValueError, OSError)): self.run_analysis(output=alias / 'new')

    def test_partial_output_rollback_and_computation_failure(self):
        actual_open = private_io.os.open
        def fail_second(path, *args, **kwargs):
            if path == 'rows.csv': raise OSError('simulated write failure')
            return actual_open(path, *args, **kwargs)
        with patch.object(private_io.os, 'open', side_effect=fail_second):
            # supports_dir_fd uses function identity; retain capability detection.
            with patch.object(private_io.os, 'supports_dir_fd', os.supports_dir_fd | {private_io.os.open}):
                with self.assertRaises(OSError): self.run_analysis()
        self.assertFalse((self.base / 'output').exists())
        with self.assertRaises(ArithmeticError): self.run_analysis(Mock(side_effect=ArithmeticError))
        with patch.object(thermal, 'source_hashes', side_effect=[{'a': 'before'}, {'a': 'after'}]):
            with self.assertRaises(ValueError): self.run_analysis()
        self.assertFalse((self.base / 'output').exists())

    def test_all_five_cli_require_explicit_context_and_do_not_echo_private_errors(self):
        for name in ('attic_hydronics', 'hydronic_constructability', 'direct_preheat',
                     'preheat_improvements', 'parallel_preheat'):
            command = [sys.executable, '-B', str(ROOT / 'scripts' / f'analyze_{name}.py')]
            missing = subprocess.run(command, capture_output=True)
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn(b'--context', missing.stderr)
            invalid = subprocess.run(command + ['--context', str(self.path), '--context-sha256', '0' * 64,
                                                '--output', str(self.base / 'output')], capture_output=True)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertEqual(invalid.stdout, b'')
            self.assertNotIn(str(self.path).encode(), invalid.stderr)
            self.assertNotIn(b'Traceback', invalid.stderr)
        self.assertFalse((self.base / 'output').exists())

    def test_actual_direct_scenarios_and_optimized_interpreter_rejection(self):
        command = [sys.executable, '-B', str(ROOT / 'scripts/analyze_direct_preheat.py'),
                   '--context', str(self.path), '--context-sha256', self.pin,
                   '--output', str(self.base / 'output')]
        result = subprocess.run(command, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads((self.base / 'output/direct-potable-preheat.json').read_text())
        self.assertEqual(len(report['scenarios']), 108)
        self.assertEqual(report['owner_water_use_context'], self.context['direct']['owner_water_use_context'])
        self.assertNotIn('source/thermal-design-constraints.json', report['source_sha256'])
        result = subprocess.run([sys.executable, '-O', *command[1:-1], str(self.base / 'optimized')], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn(b'Traceback', result.stderr)
        self.assertFalse((self.base / 'optimized').exists())


if __name__ == '__main__': unittest.main()
