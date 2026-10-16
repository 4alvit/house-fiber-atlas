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
sys.path.insert(0, str(ROOT/'scripts'))
import legacy_atlas_inputs as boundary
from build_atlas import build
spec = importlib.util.spec_from_file_location('fictional_legacy', ROOT/'examples/legacy-atlas/make_fictional_inputs.py')
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)


class LegacyAtlasTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.bindings = fixture.make(self.root/'inputs')

    def tearDown(self):
        self.temp.cleanup()

    def write(self, path, value):
        raw = boundary.encode(value)
        path.write_bytes(raw)
        return boundary.digest(raw)

    def documents(self):
        return (json.loads(Path(self.bindings['inputs']).read_text()),
                json.loads(Path(self.bindings['approval']).read_text()))

    def save(self, manifest, approval):
        self.bindings['inputs_sha256'] = self.write(Path(self.bindings['inputs']), manifest)
        self.bindings['approval_sha256'] = self.write(Path(self.bindings['approval']), approval)

    def load(self):
        b = self.bindings
        return boundary.load_inputs(b['inputs'], b['inputs_sha256'], b['approval'], b['approval_sha256'])

    def execute(self, callback=build, output=None):
        b = self.bindings
        return boundary.execute(callback, b['inputs'], b['inputs_sha256'], b['approval'], b['approval_sha256'], output or self.root/'result')

    def assert_rejected_before_build(self):
        called = []
        with self.assertRaises((ValueError, OSError)):
            self.execute(lambda inputs: called.append(True))
        self.assertEqual(called, [])
        self.assertFalse((self.root/'result').exists())

    def test_fictional_full_chain_and_historical_receipts(self):
        receipt = self.execute()
        output = self.root/'result'
        self.assertEqual(set(receipt['fresh_output_sha256']), set(boundary.contract()['products']))
        self.assertEqual(len(receipt['fresh_output_sha256']), 6)
        for name, digest in receipt['fresh_output_sha256'].items():
            self.assertEqual(boundary.digest((output/name).read_bytes()), digest)
            self.assertIn(b'Example', (output/name).read_bytes())
        for name in boundary.contract()['historical_receipts']:
            self.assertEqual((output/'historical'/name).read_bytes(), (self.root/'inputs'/name).read_bytes())
            self.assertEqual(json.loads((output/name).read_text())['status'], 'pending')
        self.assertEqual(output.stat().st_mode & 0o777, 0o700)
        for path in output.rglob('*'):
            self.assertFalse(path.is_symlink())
            self.assertEqual(path.stat().st_mode & 0o777, 0o700 if path.is_dir() else 0o600)

    def test_changed_input_and_context_need_separate_approval(self):
        for context in (False, True):
            with self.subTest(context=context):
                m, a = self.documents()
                entry = m['context'] if context else m['files']['data/inventory.json']
                path = Path(entry['path']); original = path.read_bytes()
                data = json.loads(original)
                data[next(iter(data))] = 'Unapproved replacement'
                entry['sha256'] = self.write(path, data)
                self.save(m, a)
                self.assert_rejected_before_build()
                path.write_bytes(original); entry['sha256'] = boundary.digest(original); self.save(m, a)

    def test_independent_expected_inventory_is_not_inferred_from_candidate(self):
        m, a = self.documents()
        for key, wrong in [('endpoint_ids', ['wrong']), ('dual_pair_count', 2), ('balanced_scenario_count', True)]:
            old = a['expected'][key]; a['expected'][key] = wrong
            self.save(m, a); self.assert_rejected_before_build()
            a['expected'][key] = old

    def test_missing_role_extra_approval_and_duplicate_json(self):
        m, a = self.documents(); role = 'data/design.json'
        removed = m['files'].pop(role); approval = a['file_sha256'].pop(role)
        self.save(m, a); self.assert_rejected_before_build()
        m['files'][role] = removed; a['file_sha256'][role] = approval
        a['file_sha256']['unknown'] = '0'*64
        self.save(m, a); self.assert_rejected_before_build()
        a['file_sha256'].pop('unknown'); self.save(m, a)
        path = Path(self.bindings['inputs']); raw = path.read_bytes()
        raw = b'{"schema":"duplicate",' + raw[1:]
        path.write_bytes(raw); self.bindings['inputs_sha256'] = boundary.digest(raw)
        self.assert_rejected_before_build()

    def test_traversal_absolute_and_reserved_names(self):
        m, a = self.documents()
        for name in ('../escape', '/absolute', 'data/../escape', 'data//escape', 'historical/override', boundary.RECEIPT):
            with self.subTest(name=name):
                m['files'][name] = m['files']['data/design.json']
                a['file_sha256'][name] = m['files'][name]['sha256']
                self.save(m, a); self.assert_rejected_before_build()
                del m['files'][name]; del a['file_sha256'][name]

    def test_symlink_leaf_and_parent_refused(self):
        m, a = self.documents(); role = 'data/design.json'; old = m['files'][role]['path']
        leaf = self.root/'leaf'; leaf.symlink_to(old)
        parent = self.root/'parent'; parent.symlink_to(Path(old).parent, target_is_directory=True)
        for path in (leaf, parent/Path(old).name):
            m['files'][role]['path'] = str(path)
            self.save(m, a); self.assert_rejected_before_build()

    def test_bounded_count_and_regular_file_size(self):
        m, a = self.documents()
        while len(m['files']) <= 256:
            name = 'extra/'+str(len(m['files']))
            m['files'][name] = m['files']['data/design.json']
            a['file_sha256'][name] = m['files'][name]['sha256']
        self.save(m, a); self.assert_rejected_before_build()
        # Sparse fixture checks fstat's bound without allocating a giant input.
        path = self.root/'oversize'
        with path.open('wb') as handle:
            handle.truncate(32*1024*1024+1)
        with self.assertRaises(ValueError): boundary.pinned({'path':str(path),'sha256':'0'*64}, 32*1024*1024)

    def test_single_pass_literal_escaping_and_adjacent_markers(self):
        text = '雪😀 <script>{x}</script> "quote" \'single\' __LAC_html__'
        obj = boundary.Inputs({'context':{'html':'html','jsx':'jsx','js':'js"'}}, {}, {'html':text,'jsx':text,'js':text})
        result = obj.interpolate('__DYNAMIC____LAC_html__', {'__DYNAMIC__':'1'})
        self.assertTrue(result.startswith('1雪😀 &lt;script&gt;'))
        self.assertIn('__LAC_html__', result)  # Never recursively interpret input text.
        self.assertNotIn('<script>', result)
        self.assertIn('&#123;x&#125;', obj.interpolate('__LAC_jsx__', {}))
        encoded = obj.interpolate('__LAC_js__', {})
        self.assertEqual(json.loads(encoded), text)
        self.assertNotIn('</script>', encoded)

    def test_quoted_attributes_use_attribute_encoding_not_js_backslashes(self):
        from html import unescape
        text = '"quoted" {brace} & </script> 雪😀'
        for kind in ('jsx-attr"', 'html-attr"'):
            obj = boundary.Inputs({'context':{'slot':kind}}, {}, {'slot':text})
            encoded = obj.interpolate('__LAC_slot__', {})
            self.assertEqual(encoded[0], '"')
            self.assertEqual(encoded[-1], '"')
            self.assertNotIn('"', encoded[1:-1])
            self.assertEqual(unescape(encoded[1:-1]), text)
            self.assertNotIn('</script>', encoded)
            self.assertIn('&amp;', encoded)

    def test_approved_markup_and_template_fragments_cannot_close_script(self):
        text = '<option>"quoted" & </ScRiPt> 雪😀</option>'
        obj = boundary.Inputs({'context':{'slot':'js-markup"'}}, {}, {'slot':text})
        encoded = obj.interpolate('__LAC_slot__', {})
        self.assertEqual(json.loads(encoded), text)
        self.assertNotIn('</script', encoded.lower())
        template = '` ${notCode} </script> 雪😀'
        obj = boundary.Inputs({'context':{'slot':'js-template'}}, {}, {'slot':template})
        encoded = obj.interpolate('__LAC_slot__', {})
        self.assertIn('\\`', encoded)
        self.assertIn('\\${notCode}', encoded)
        self.assertNotIn('</script', encoded.lower())

    def test_real_build_uses_external_notes_and_short_stat_text(self):
        import re
        self.execute()
        output = self.root/'result'
        page = (output/'single-switch-comparison.html').read_text()
        self.assertEqual(re.search(r'const notes=\{(.*?)\};', page).group(1),
                         "V1:'Example',V2:'Example',V3:'Example'")
        canvas = (output/'house-fiber-atlas.canvas.tsx').read_text()
        self.assertIn('<Stat value="Example"', canvas)

    def test_loaded_snapshot_not_reread_and_source_changes_refused(self):
        spec, files, context, _, _ = self.load()
        old = files['data/design.json']
        (self.root/'inputs/data/design.json').write_bytes(b'changed afterwards')
        obj = boundary.Inputs(spec, files, context)
        self.assertEqual((obj.root/'data/design.json').read_bytes(), old)
        # Restore the fixture; simulate only the before/after source guard.
        (self.root/'inputs/data/design.json').write_bytes(old)
        with patch.object(boundary, 'source_snapshot', side_effect=[{'code':b'old'}, {'code':b'new'}]):
            with self.assertRaisesRegex(ValueError, 'changed source'):
                self.execute()
        self.assertFalse((self.root/'result').exists())

    def test_builder_failure_and_existing_output_preserve_files(self):
        def fail(inputs):
            (inputs.root/boundary.contract()['products'][0]).write_text('partial')
            raise ValueError('deliberate')
        with self.assertRaises(ValueError): self.execute(fail)
        self.assertFalse((self.root/'result').exists())
        output = self.root/'result'; output.mkdir(); (output/'keep').write_bytes(b'original')
        with self.assertRaises(FileExistsError): self.execute()
        self.assertEqual(list(output.iterdir()), [output/'keep'])
        self.assertEqual((output/'keep').read_bytes(), b'original')

    def test_cli_optimized_and_invalid_inputs_emit_only_generic_error(self):
        b = self.bindings
        args = [str(ROOT/'scripts/build_atlas.py'), '--inputs', b['inputs'], '--inputs-sha256', b['inputs_sha256'],
                '--approval', b['approval'], '--approval-sha256', b['approval_sha256'], '--output', str(self.root/'cli-output')]
        for flags in (['-O'], []):
            if not flags:
                Path(b['inputs']).write_text('{"private":"DO-NOT-LOG"}')
            done = subprocess.run([sys.executable,'-B',*flags,*args],capture_output=True,text=True)
            self.assertNotEqual(done.returncode,0)
            self.assertEqual(done.stdout,'')
            self.assertIn('Atlas rendering failed:',done.stderr)
            self.assertNotIn('DO-NOT-LOG',done.stderr)
            self.assertNotIn(str(self.root),done.stderr)
            self.assertNotIn('Traceback',done.stderr)
            self.assertFalse((self.root/'cli-output').exists())

    def test_import_all_builders_does_not_run_them(self):
        code = 'import sys;sys.path.insert(0,'+repr(str(ROOT/'scripts'))+');import build_atlas,build_dual_atlas,build_deep_review'
        before = sorted(p.relative_to(self.root) for p in self.root.rglob('*'))
        done = subprocess.run([sys.executable,'-B','-c',code],cwd=self.root,capture_output=True,text=True)
        self.assertEqual(done.returncode,0,done.stderr)
        self.assertEqual(done.stdout,'')
        self.assertEqual(before,sorted(p.relative_to(self.root) for p in self.root.rglob('*')))


if __name__ == '__main__': unittest.main()
