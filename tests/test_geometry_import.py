"""Explicit-source geometry import, using independently fictional inputs."""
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
import extract_source as importer


class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.model = json.loads((ROOT / 'examples/geometry-model.json').read_text())
        self.config = json.loads((ROOT / 'examples/geometry-import.json').read_text())
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name).resolve()
        self.model_path = self.directory / 'model.json'
        self.config_path = self.directory / 'config.json'
        self.model_path.write_text(json.dumps(self.model))
        self.config_path.write_text(json.dumps(self.config))

    def test_independent_rectangle_and_explicit_names(self):
        result = importer.extract(self.model, self.config)
        self.assertEqual(result['attic_footprint'], [[0, 0], [10, 0], [10, 6], [0, 6]])
        self.assertEqual(result['rooms'][0]['polygon'], [[0, 0], [4, 0], [4, 3], [0, 3]])
        self.assertEqual(result['rooms'][0]['name'], 'Laboratory A')
        self.assertEqual(result['openings'][0]['rect_m'], [4, 1, 4, 2])

    def test_nonuniform_interpolation_and_extrapolation(self):
        axis = importer.anchors([[0, 0], [10, 2], [20, 5]])
        self.assertEqual(importer.interp(5, axis), 1)
        self.assertEqual(importer.interp(15, axis), 3.5)
        self.assertEqual(importer.interp(30, axis), 8)

    def test_ambiguous_or_nonfinite_inputs_rejected(self):
        for payload in ['{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}']:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                importer.load_json(payload)
        for anchors in ([[0,0],[0,1]], [[0,0],[1,-1]], [[0,0],[True,1]]):
            with self.subTest(anchors=anchors), self.assertRaises(ValueError):
                importer.anchors(anchors)

    def test_incomplete_names_and_schema_rejected(self):
        for config in ({**self.config, 'schema':'other'}, {**self.config, 'unknown':1},
                       {**self.config, 'room_names':{'A':'only one'}}):
            with self.subTest(config=config), self.assertRaises(ValueError):
                importer.extract(self.model, config)

    def test_output_receipt_hashes_actual_bytes_and_does_not_copy_plan_implicitly(self):
        out = self.directory / 'result'
        receipt = importer.import_geometry(self.model_path, self.config_path, out)
        self.assertEqual(set(p.name for p in out.iterdir()), {'architecture.json','provenance.json','import-receipt.json'})
        for name, digest in receipt['outputs'].items():
            self.assertEqual(hashlib.sha256((out/name).read_bytes()).hexdigest(), digest)
        self.assertEqual(out.stat().st_mode & 0o777, 0o700)
        self.assertTrue(all(p.stat().st_mode & 0o777 == 0o600 for p in out.iterdir()))

    def test_wrong_provenance_fails_before_output_creation(self):
        self.config['provenance']['source_model_sha256'] = '0'*64
        self.config_path.write_text(json.dumps(self.config))
        out = self.directory / 'result'
        with self.assertRaisesRegex(ValueError, 'provenance'):
            importer.import_geometry(self.model_path, self.config_path, out)
        self.assertFalse(out.exists())

    def test_existing_output_and_checkout_output_never_overwritten(self):
        existing = self.directory / 'result'
        existing.mkdir()
        sentinel = existing / 'keep'
        sentinel.write_text('untouched')
        with self.assertRaises(FileExistsError):
            importer.import_geometry(self.model_path, self.config_path, existing)
        self.assertEqual(sentinel.read_text(), 'untouched')
        with self.assertRaisesRegex(ValueError, 'outside'):
            importer.import_geometry(self.model_path, self.config_path, ROOT/'never-create')
        self.assertFalse((ROOT/'never-create').exists())

    def test_symlink_inputs_and_output_parent_rejected(self):
        link = self.directory / 'link.json'
        link.symlink_to(self.model_path)
        with self.assertRaises(OSError):
            importer.read_regular(link, 100000)
        nested = self.directory / 'nested'
        nested.mkdir()
        alias = self.directory / 'alias'
        alias.symlink_to(nested, target_is_directory=True)
        with self.assertRaises(OSError):
            importer.import_geometry(self.model_path, self.config_path, alias/'result')
        self.assertFalse((nested/'result').exists())

    def test_bounded_regular_files(self):
        with self.assertRaises(ValueError):
            importer.read_regular(self.model_path, 1)
        fifo = self.directory / 'pipe'
        os.mkfifo(fifo)
        with self.assertRaises(ValueError):
            importer.read_regular(fifo, 100)

    def test_input_parent_replacement_cannot_redirect_open(self):
        selected = self.directory/'selected'
        selected.mkdir()
        (selected/'model.json').write_bytes(b'original')
        other = self.directory/'other'
        other.mkdir()
        (other/'model.json').write_bytes(b'replacement')
        actual_open = os.open
        replaced = False

        def open_with_swap(path, flags, *args, **kwargs):
            nonlocal replaced
            if path == 'model.json' and kwargs.get('dir_fd') is not None and not replaced:
                selected.rename(self.directory/'retained')
                selected.symlink_to(other, target_is_directory=True)
                replaced = True
            return actual_open(path, flags, *args, **kwargs)

        with patch.object(importer.os, 'open', side_effect=open_with_swap), \
             patch.object(importer.os, 'supports_dir_fd', os.supports_dir_fd | {importer.os.open}):
            self.assertEqual(importer.read_regular(selected/'model.json',100), b'original')
        self.assertTrue(replaced)

    def test_optional_image_is_explicit_and_byte_exact(self):
        image = self.directory/'image.png'
        image.write_bytes(b'synthetic-image-fixture')
        out = self.directory/'result'
        receipt = importer.import_geometry(self.model_path,self.config_path,out,image)
        self.assertEqual((out/'source-plan.png').read_bytes(),image.read_bytes())
        self.assertIn('source-plan.png',receipt['outputs'])

    def test_import_does_not_read_adjacent_sources(self):
        spec = importlib.util.spec_from_file_location('isolated_geometry_import', ROOT/'scripts/extract_source.py')
        module = importlib.util.module_from_spec(spec)
        with patch.object(Path, 'read_text', side_effect=AssertionError('implicit source read')):
            spec.loader.exec_module(module)

    def test_cli_requires_explicit_inputs_without_effects(self):
        result = subprocess.run([sys.executable,'-B',str(ROOT/'scripts/extract_source.py')],
                                cwd=self.directory,capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('--model',result.stderr)
        self.assertEqual(set(p.name for p in self.directory.iterdir()),{'model.json','config.json'})


if __name__ == '__main__':
    unittest.main()
