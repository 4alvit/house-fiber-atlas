"""Verify an explicitly approved private bundle without discovering host files."""
import argparse
import fnmatch
import hashlib
import io
import json
import math
from pathlib import Path
import re

from PIL import Image
from private_io import ROOT, encode, load_json, read_regular
from thermal_report_bundle import write_bundle
from thermal_report_inputs import bounded, exact, logical

MODES = ('current-baseline', 'historical-source-variant')
MAX_BYTES = 128 * 1024 * 1024
MAX_GRID = 10000
MAX_WORK = 50_000_000


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def contract():
    return load_json(read_regular(ROOT/'scripts/legacy_verifier_contracts.json', 128*1024))


def pin(value):
    if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('Independent digest required')
    return value


def pinned(path, expected, limit):
    raw = read_regular(path, limit)
    if digest(raw) != pin(expected):
        raise ValueError('Private input digest mismatch')
    return raw


def decode(raw):
    value = load_json(raw)
    bounded(value)
    return value


def context_values(raw, spec):
    obj = decode(raw)
    exact(obj, spec)
    for key, value in obj.items():
        kind = spec[key]
        valid = {'int': type(value) is int, 'float': type(value) in (int, float),
                 'str': isinstance(value, str), 'list': isinstance(value, list),
                 'tuple': isinstance(value, list), 'set': isinstance(value, list),
                 'dict': isinstance(value, dict)}[kind]
        if not valid:
            raise ValueError('Invalid expected value type')
        if type(value) in (int, float) and (not math.isfinite(value) or not 0 <= value <= 1_000_000):
            raise ValueError('Expected number out of range')
        if isinstance(value, str) and (len(value) > 8192 or any(ord(c) < 32 for c in value)):
            raise ValueError('Invalid expected text')
        if isinstance(value, (list, dict)) and len(value) > 256:
            raise ValueError('Expected collection too large')
        if kind == 'set':
            if any(not isinstance(x, str) for x in value) or len(value) != len(set(value)):
                raise ValueError('Expected identity set is invalid')
            obj[key] = set(value)
        elif kind == 'tuple':
            obj[key] = tuple(value)
    return obj


def calculation_bounds(files, kind):
    """Limit work before the original matrix, grid and scenario loops start."""
    if kind == 'base':
        a = decode(files['source/architecture.json'])
        d = decode(files['data/design.json'])
        r = decode(files['data/results.json'])
        vertices, endpoints, grid = a['attic_footprint'], d['endpoints'], r['grid']
        if not all(isinstance(v, list) for v in (vertices, endpoints, grid)):
            raise ValueError('Invalid geometry inventory')
        nv, ne, ng = len(vertices), len(endpoints), len(grid)
        if (not 3 <= nv <= 64 or not 1 <= ne <= 128 or not 1 <= ng <= MAX_GRID
                or nv**3 + nv*ne*ng > MAX_WORK):
            raise ValueError('Geometry work limit')
        for key in ('cables', 'garage_riser_alternatives', 'summary', 'garage_roof_sensitivity'):
            if not isinstance(r[key], list) or len(r[key]) > 20000:
                raise ValueError('Route inventory limit')
    else:
        for name in ('data/deep-power-analysis.json', 'data/deep-route-analysis.json',
                     'data/deep-network-review.json', 'data/feeder-options.json',
                     'data/final-decision.json', 'data/mist-placement-analysis.json'):
            value = decode(files[name])
            if not isinstance(value, dict):
                raise ValueError('Invalid report shape')
            for key in ('scenarios', 'sensitivity', 'open_parallel_branch', 'candidates',
                        'failure_domains', 'conductor_comparison', 'geometry_comparison',
                        'corridor_scenarios', 'conversion_comparison'):
                if key in value and (not isinstance(value[key], list) or len(value[key]) > 20000):
                    raise ValueError('Scenario inventory limit')


def load_inputs(kind, path, expected, approval_path, approval_expected):
    if kind not in ('base', 'deep'):
        raise ValueError('Unknown verifier')
    spec = contract()
    manifest = decode(pinned(path, expected, 512*1024))
    approval = decode(pinned(approval_path, approval_expected, 512*1024))
    exact(manifest, ('schema','mode','files','directories','context','attestation_roles'))
    exact(approval, ('schema','mode','file_sha256','directories','context_sha256','attestation_roles'))
    if (manifest['schema'] != 'house-fiber-atlas.legacy-verifier-inputs.v1'
            or approval['schema'] != 'house-fiber-atlas.legacy-verifier-approval.v1'
            or manifest['mode'] not in MODES or manifest['mode'] != approval['mode']):
        raise ValueError('Invalid verification scope')
    files = manifest['files']
    if (not isinstance(files, dict) or not 1 <= len(files) <= 256
            or set(files) != set(approval['file_sha256'])
            or not set(spec['required'][kind]).issubset(files)):
        raise ValueError('Invalid private file inventory')
    snapshots = {}; total = 0
    for name, entry in files.items():
        logical(name); exact(entry, ('path','sha256'))
        if not isinstance(entry['path'], str) or not Path(entry['path']).is_absolute():
            raise ValueError('Absolute input binding required')
        if pin(entry['sha256']) != pin(approval['file_sha256'][name]):
            raise ValueError('Input is not independently approved')
        raw = pinned(entry['path'], entry['sha256'], 32*1024*1024)
        total += len(raw)
        if total > MAX_BYTES:
            raise ValueError('Private package too large')
        snapshots[name] = raw
    directories = manifest['directories']
    if (not isinstance(directories, dict) or directories != approval['directories']
            or set(directories) != {'figures','review-figures','thermal-figures'}):
        raise ValueError('Invalid directory approval')
    for folder, members in directories.items():
        if (not isinstance(members, list) or len(members) != len(set(members))
                or set(members) != {n for n in files if n.startswith(folder+'/')}):
            raise ValueError('Directory membership mismatch')
    roles = manifest['attestation_roles']
    if not isinstance(roles, dict) or roles != approval['attestation_roles'] or len(roles) > 128:
        raise ValueError('Invalid attestation role map')
    for reference, role in roles.items():
        logical(reference); logical(role)
        if role not in snapshots:
            raise ValueError('Unbound attestation role')
    exact(manifest['context'], ('path','sha256'))
    context_entry = manifest['context']
    if (not isinstance(context_entry['path'], str) or not Path(context_entry['path']).is_absolute()
            or pin(context_entry['sha256']) != pin(approval['context_sha256'])):
        raise ValueError('Expected values are not independently approved')
    context_raw = pinned(context_entry['path'], context_entry['sha256'], 128*1024)
    values = context_values(context_raw, spec['context_types'])
    calculation_bounds(snapshots, kind)
    return Files(kind, snapshots, directories, roles, values), {
        'mode': manifest['mode'], 'manifest_sha256': expected, 'approval_sha256': approval_expected,
        'context_sha256': digest(context_raw), 'file_sha256': {n:digest(b) for n,b in snapshots.items()},
        'directory_membership': directories, 'attestation_roles': roles}


class InputPath:
    """Finite logical namespace. It never implements the host filesystem protocol."""
    def __init__(self, owner, name=''):
        self.owner, self.name = owner, name

    def __truediv__(self, value):
        if isinstance(value, str) and value.endswith('/'):
            value = value[:-1]
        logical(value)
        joined = self.name+'/'+value if self.name else value
        logical(joined)
        return InputPath(self.owner, joined)

    def read_bytes(self):
        return self.owner.files[self.name]

    def read_text(self):
        return self.read_bytes().decode('utf-8')

    def open(self):
        return io.StringIO(self.read_text())

    def exists(self):
        return self.name in self.owner.files or self.name in self.owner.directories

    def glob(self, pattern):
        if pattern not in ('*.svg','*.png') or self.name not in self.owner.directories:
            raise ValueError('Unsupported private directory lookup')
        return [InputPath(self.owner, n) for n in self.owner.directories[self.name]
                if '/' not in n[len(self.name)+1:] and fnmatch.fnmatch(n.rsplit('/',1)[-1], pattern)]

    def write_text(self, value):
        if self.name != self.owner.allowed or self.owner.generated or not isinstance(value, str):
            raise ValueError('Unexpected verification output')
        raw = value.encode('utf-8')
        if len(raw) > 1024*1024:
            raise ValueError('Verification report too large')
        self.owner.generated[self.name] = raw


class Files:
    def __init__(self, kind, files, directories, roles, expected):
        self.files, self.directories, self.roles, self.expected = files, directories, roles, expected
        self.root = InputPath(self)
        self.generated = {}
        self.allowed = 'exports/'+('verification.json' if kind == 'base' else 'deep-verification.json')

    def source_bytes(self, reference):
        logical(reference)
        return self.files[self.roles[reference]]

    def companion_text(self):
        return self.files['explicit-companion.canvas.tsx'].decode('utf-8')

    def image(self, path):
        image = Image.open(io.BytesIO(path.read_bytes()))
        if image.width*image.height > 20_000_000:
            image.close()
            raise ValueError('Image pixel limit')
        return image


def source_hashes(kind):
    script = 'verify.py' if kind == 'base' else 'verify_deep_review.py'
    return {name:digest(read_regular(ROOT/'scripts'/name, 1024*1024)) for name in
            (script,'legacy_atlas_verification.py','legacy_verifier_contracts.json',
             'private_io.py','thermal_report_inputs.py','thermal_report_bundle.py')}


def execute(kind, callback, path, expected, approval, approval_expected, output):
    if not __debug__:
        raise ValueError('Verification assertions must be enabled')
    package, inputs = load_inputs(kind, path, expected, approval, approval_expected)
    before = source_hashes(kind)
    callback(package)
    if before != source_hashes(kind) or set(package.generated) != {package.allowed}:
        raise ValueError('Changed verifier or incomplete output')
    report_name = package.allowed.split('/')[-1]
    outputs = {report_name:package.generated[package.allowed]}
    receipt = {'schema':'house-fiber-atlas.legacy-verifier-execution.v1', 'verifier':kind,
               'inputs':inputs, 'source_sha256':before,
               'result_sha256':digest(outputs[report_name]),
               'scope':'Assertions on explicitly supplied files; not fresh pipeline qualification, installed Canvas or field commissioning.'}
    outputs['verification-execution.json'] = encode(receipt)
    write_bundle(output, outputs, outputs)
    return receipt


def run(kind, callback):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('inputs','approval','output'):
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--inputs-sha256', required=True)
    parser.add_argument('--approval-sha256', required=True)
    args = parser.parse_args()
    try:
        execute(kind, callback, args.inputs, args.inputs_sha256, args.approval, args.approval_sha256, args.output)
    except Exception:
        # Parser/library failures can carry private input values too. Keep their
        # diagnostics available to API callers, never echo them from the CLI.
        parser.exit(1, 'Verification failed: check approved inputs, historical source bindings and a new output path.\n')
    print(json.dumps({'verifier':kind,'result':'passed','scope':'supplied files only'}))
