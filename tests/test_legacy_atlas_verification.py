"""Independent route/electrical fixtures and fail-closed private snapshot checks."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
sys.path.insert(0,str(ROOT/'examples/legacy-verification'))
import legacy_atlas_verification as api
import make_fictional_inputs as fixture
import verify
import verify_deep_review


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve()
        self.args=fixture.make(self.root/'inputs')
        self.m,self.a=self.args[0],self.args[2]

    def params(self):
        return self.m,api.digest(self.m.read_bytes()),self.a,api.digest(self.a.read_bytes())

    def run_verifier(self,kind='base',name='out',callback=None):
        callback=callback or (verify.verify if kind=='base' else verify_deep_review.verify)
        return api.execute(kind,callback,*self.params(),self.root/name)

    def mutate(self,role,change,approve=True):
        m=json.loads(self.m.read_text());a=json.loads(self.a.read_text());p=Path(m['files'][role]['path'])
        content=change(p.read_bytes());p.write_bytes(content)
        m['files'][role]['sha256']=api.digest(content)
        if approve:a['file_sha256'][role]=api.digest(content)
        self.m.write_bytes(api.encode(m));self.a.write_bytes(api.encode(a))

    def json_mutate(self,role,change,approve=True):
        def apply(raw):
            value=json.loads(raw);change(value);return api.encode(value)
        self.mutate(role,apply,approve)

    def test_actual_fictional_route_and_electrical_verifiers(self):
        for kind in ['base','deep']:
            receipt=self.run_verifier(kind,kind)
            self.assertEqual(receipt['inputs']['mode'],'current-baseline')
            self.assertEqual((self.root/kind).stat().st_mode&0o777,0o700)
            self.assertEqual(len(list((self.root/kind).iterdir())),2)
            self.assertTrue(all(p.stat().st_mode&0o777==0o600 for p in (self.root/kind).iterdir()))
        # Oracles are independent fixture constants, not read back from a produced result.
        report=json.loads((self.root/'base/verification.json').read_text())
        self.assertEqual((report['routes'],report['grid_points_checked']),(1,2))
        deep=json.loads((self.root/'deep/deep-verification.json').read_text())
        self.assertEqual((deep['dc_scenario_count'],deep['current_feeder_scenario_count']),(1,1))

    def test_unapproved_file_or_expected_values_rejected_before_callback(self):
        self.mutate('README.md',lambda b:b+b'changed',approve=False)
        callback=Mock()
        with self.assertRaises(ValueError):self.run_verifier(callback=callback)
        callback.assert_not_called();self.assertFalse((self.root/'out').exists())
        m=json.loads(self.m.read_text());a=json.loads(self.a.read_text());a['file_sha256']['README.md']=m['files']['README.md']['sha256'];self.a.write_bytes(api.encode(a))
        p=Path(m['context']['path']);value=json.loads(p.read_text());value['base.endpoint_count']=2;p.write_bytes(api.encode(value));m['context']['sha256']=api.digest(p.read_bytes());self.m.write_bytes(api.encode(m))
        with self.assertRaises(ValueError):self.run_verifier(callback=callback)
        callback.assert_not_called()

    def test_old_source_attestation_is_not_silently_rebound(self):
        self.mutate('source/example-producer.py',lambda b:b+b'changed')
        with self.assertRaises(AssertionError):self.run_verifier('deep')
        self.assertFalse((self.root/'out').exists())

    def test_route_geometry_grid_csv_and_image_mutations_fail(self):
        changes=[('data/results.json',lambda v:v['cables'][0].update(geometric_m=9)),
                 ('data/results.json',lambda v:v['grid'][0].__setitem__(2,9)),
                 ('data/results.json',lambda v:v['cables'][0].update(attic_m=4))]
        original=(self.root/'inputs/data/results.json').read_bytes()
        for index,(role,change) in enumerate(changes):
            with self.subTest(index=index):
                self.mutate(role,lambda b:original);self.json_mutate(role,change)
                with self.assertRaises(AssertionError):self.run_verifier(name='bad'+str(index))
                self.assertFalse((self.root/('bad'+str(index))).exists())
        self.mutate('data/results.json',lambda b:original)
        for i,(role,content) in enumerate([('exports/cable-schedule.csv',b'endpoint\n'),
                  ('figures/example.svg',b'<broken'),('figures/example.png',b'invalid png')]):
            saved=(self.root/'inputs'/role).read_bytes();self.mutate(role,lambda b:content)
            with self.assertRaises(Exception):self.run_verifier(name='file'+str(i))
            self.assertFalse((self.root/('file'+str(i))).exists());self.mutate(role,lambda b:saved)

    def test_electrical_embedded_and_companion_mutations_fail(self):
        role='data/deep-power-analysis.json';original=(self.root/'inputs'/role).read_bytes()
        self.json_mutate(role,lambda v:v['scenarios'][0].update(pse_voltage_v=21))
        with self.assertRaises(AssertionError):self.run_verifier('deep','electrical')
        self.mutate(role,lambda b:original)
        self.mutate('atlas.html',lambda b:b.replace(b'"cut": 12',b'"cut": 11'))
        with self.assertRaises(AssertionError):self.run_verifier('deep','embedded')
        self.mutate('atlas.html',lambda b:b.replace(b'"cut": 11',b'"cut": 12'))
        self.mutate('explicit-companion.canvas.tsx',lambda b:b+b'changed')
        with self.assertRaises(AssertionError):self.run_verifier('deep','companion')
        self.assertFalse(any((self.root/n).exists() for n in ['electrical','embedded','companion']))

    def test_geometry_and_scenario_bounds_precede_callback(self):
        cases=[('source/architecture.json',lambda v:v.update(attic_footprint=[[0,0]]*65),'base'),
               ('data/design.json',lambda v:v.update(endpoints=[{}]*129),'base'),
               ('data/results.json',lambda v:v.update(grid=[[0,0,0]]*10001),'base'),
               ('data/deep-power-analysis.json',lambda v:v.update(scenarios=[{}]*20001),'deep')]
        for role,change,kind in cases:
            with self.subTest(role=role):
                original=(self.root/'inputs'/role).read_bytes();self.json_mutate(role,change);callback=Mock()
                with self.assertRaises(ValueError):self.run_verifier(kind,callback=callback)
                callback.assert_not_called();self.assertFalse((self.root/'out').exists());self.mutate(role,lambda b:original)

    def test_image_size_checked_before_decoding(self):
        package,_=api.load_inputs('base',*self.params())
        image=Mock(width=20_000_001,height=1)
        with patch.object(api.Image,'open',return_value=image):
            with self.assertRaises(ValueError):package.image(package.root/'figures/example.png')
        image.close.assert_called_once();image.verify.assert_not_called()

    def test_missing_duplicate_and_unlisted_paths_rejected(self):
        m=json.loads(self.m.read_text());saved=self.m.read_bytes()
        del m['files']['data/design.json'];self.m.write_bytes(api.encode(m))
        with self.assertRaises(ValueError):self.run_verifier()
        self.m.write_bytes(saved.replace(b'"schema":',b'"schema":"duplicate","schema":',1))
        with self.assertRaises(ValueError):self.run_verifier()
        self.m.write_bytes(saved);package,_=api.load_inputs('base',*self.params())
        for path in ['../outside','/absolute','a/../b','a//b','a\\b','./a']:
            with self.subTest(path=path),self.assertRaises(ValueError):package.root/path
        self.assertTrue((package.root/'figures/').exists())
        self.assertFalse((package.root/'not-enumerated').exists())
        with self.assertRaises(KeyError):package.source_bytes('not-enumerated')

    def test_symlink_inputs_and_parents_rejected(self):
        m=json.loads(self.m.read_text());p=Path(m['files']['README.md']['path']);real=p.with_name('real.md');p.rename(real);p.symlink_to(real)
        with self.assertRaises(OSError):self.run_verifier()
        p.unlink();real.rename(p)
        alias=self.root/'alias';alias.symlink_to(self.root/'inputs',target_is_directory=True);m['files']['README.md']['path']=str(alias/'README.md');self.m.write_bytes(api.encode(m))
        with self.assertRaises(OSError):self.run_verifier()

    def test_snapshot_bytes_are_not_reread_during_verification(self):
        def callback(package):
            (self.root/'inputs/data/results.json').write_bytes(b'changed after snapshot')
            verify.verify(package)
        self.run_verifier(callback=callback)

    def test_source_change_and_callback_failure_leave_no_outputs(self):
        with patch.object(api,'source_hashes',side_effect=[{'a':'one'},{'a':'two'}]):
            with self.assertRaises(ValueError):self.run_verifier()
        self.assertFalse((self.root/'out').exists())
        def fail(package):
            (package.root/'exports/verification.json').write_text('partial')
            raise AssertionError('synthetic failure')
        with self.assertRaises(AssertionError):self.run_verifier(callback=fail)
        self.assertFalse((self.root/'out').exists())
        (self.root/'out').mkdir();(self.root/'out/preserved').write_text('existing')
        with self.assertRaises(FileExistsError):self.run_verifier()
        self.assertEqual((self.root/'out/preserved').read_text(),'existing')

    def test_import_does_not_read_site_data(self):
        for filename in ['verify.py','verify_deep_review.py']:
            spec=importlib.util.spec_from_file_location('import_test',ROOT/'scripts'/filename)
            module=importlib.util.module_from_spec(spec)
            with patch.object(Path,'read_text',side_effect=AssertionError('site read')):
                spec.loader.exec_module(module)

    def test_cli_optimized_or_invalid_inputs_fail_generically(self):
        for optimized in [False,True]:
            command=[sys.executable,'-B']+(['-O'] if optimized else [])+[str(ROOT/'scripts/verify.py'),
                '--inputs',str(self.m),'--inputs-sha256','0'*64,'--approval',str(self.a),
                '--approval-sha256',api.digest(self.a.read_bytes()),'--output',str(self.root/'cli')]
            result=subprocess.run(command,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0);self.assertNotIn('Traceback',result.stderr)
            self.assertNotIn(str(self.m),result.stderr);self.assertFalse((self.root/'cli').exists())

    def test_cli_approved_malformed_payloads_do_not_echo_private_diagnostics(self):
        cases=[('figures/example.svg',b'<private-malformed-marker', 'base'),
               ('data/design.json',b'{"private-malformed-marker":', 'base'),
               ('data/deep-power-analysis.json',api.encode({'scenarios':[]}), 'deep')]
        for index,(role,content,kind) in enumerate(cases):
            original=(self.root/'inputs'/role).read_bytes()
            self.mutate(role,lambda b:content)
            manifest,manifest_pin,approval,approval_pin=self.params()
            script='verify.py' if kind=='base' else 'verify_deep_review.py'
            output=self.root/('invalid-cli-'+str(index))
            result=subprocess.run([sys.executable,'-B',str(ROOT/'scripts'/script),
                '--inputs',str(manifest),'--inputs-sha256',manifest_pin,
                '--approval',str(approval),'--approval-sha256',approval_pin,
                '--output',str(output)],capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertEqual(result.stdout,'')
            self.assertEqual(result.stderr,'Verification failed: check approved inputs, historical source bindings and a new output path.\n')
            self.assertFalse(output.exists())
            self.mutate(role,lambda b:original)


if __name__=='__main__':unittest.main()
