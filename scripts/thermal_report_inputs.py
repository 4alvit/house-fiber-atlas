"""Pinned offline report inputs, immutable file namespace and private publication.

Attachments are explicitly enumerated, never discovered, downloaded or executed.
Their historical evidence is not a fresh verification of the generated report.
"""
import argparse
import hashlib
import html
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
from urllib.parse import quote, unquote, urlsplit
from html.parser import HTMLParser

from private_io import ROOT, encode, load_json, read_regular
from thermal_report_bundle import write_bundle

SCHEMA = 'house-fiber-atlas.thermal-report-inputs.v1'
MAX_BYTES = 128 * 1024 * 1024
DIRECTORIES = ('figures', 'review-figures', 'thermal-figures')
RECEIPTS = ('exports/thermal-study-verification.json', 'exports/improvement-study-verification.json')
REPORTS = ('thermal', 'improvement')
COMMON = ('data/direct-potable-preheat.json', 'data/ventilation-heat-recovery.json',
          'source/heat-pump-water-heater.json', 'source/room-ventilator.json',
          'source/thermal-design-constraints.json', 'data/thermal-layout.json',
          'data/room-ventilation-layout.json', 'data/preheat-improvements.json',
          'source/preheat-design-selection.json', 'data/parallel-preheat-expansion.json')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError('Unexpected input fields')


def logical(name):
    if not isinstance(name, str) or not name or len(name) > 512:
        raise ValueError('Invalid logical name')
    parts = PurePosixPath(name).parts
    if (name != '/'.join(parts) or len(parts) > 8 or any(p in ('.', '..', '/') for p in parts)
            or not re.fullmatch(r'[A-Za-z0-9_./-]+', name)):
        raise ValueError('Invalid logical name')
    return name


def bounded(value):
    pending = [(value, 0)]
    visited = 0
    while pending:
        item, depth = pending.pop()
        visited += 1
        if visited > 2_000_000 or depth > 40:
            raise ValueError('JSON expansion limit')
        if isinstance(item, dict):
            pending.extend((part, depth + 1) for pair in item.items() for part in pair)
        elif isinstance(item, list):
            pending.extend((part, depth + 1) for part in item)
        elif isinstance(item, str) and (len(item) > 65536 or '\x00' in item):
            raise ValueError('JSON text limit')
        elif type(item) in (int, float) and not math.isfinite(item):
            raise ValueError('Nonfinite number')


def pinned(entry, limit):
    exact(entry, ('path', 'sha256'))
    if (not isinstance(entry['path'], str) or not Path(entry['path']).is_absolute()
            or not isinstance(entry['sha256'], str) or not re.fullmatch('[0-9a-f]{64}', entry['sha256'])):
        raise ValueError('Invalid pinned input')
    raw = read_regular(entry['path'], limit)
    if digest(raw) != entry['sha256']:
        raise ValueError('Input digest mismatch')
    return raw


def load_inputs(path, pin):
    if not isinstance(pin, str) or not re.fullmatch('[0-9a-f]{64}', pin):
        raise ValueError('Independent manifest digest required')
    raw = read_regular(path, 512 * 1024)
    if digest(raw) != pin:
        raise ValueError('Manifest digest mismatch')
    manifest = load_json(raw)
    exact(manifest, ('schema', 'files', 'attachments', 'directories', 'context', 'expected', 'source_files'))
    if manifest['schema'] != SCHEMA or not isinstance(manifest['files'], dict) or not 1 <= len(manifest['files']) <= 256:
        raise ValueError('Invalid report manifest')
    attachments = manifest['attachments']
    if (not isinstance(attachments, list) or not attachments or len(attachments) != len(set(attachments))
            or not set(attachments).issubset(manifest['files'])
            or not set(RECEIPTS).issubset(manifest['files'])
            or any(name.startswith('historical/') or name == 'thermal-report-execution.json' for name in attachments)):
        raise ValueError('Invalid attachment inventory')
    exact(manifest['directories'], DIRECTORIES)
    for folder, members in manifest['directories'].items():
        if (not isinstance(members, list) or len(members) != len(set(members))
                or set(members) != {name for name in attachments if name.startswith(folder + '/')}):
            raise ValueError('Directory membership mismatch')
    snapshots = {}
    total = 0
    for name, entry in manifest['files'].items():
        logical(name)
        content = pinned(entry, 32 * 1024 * 1024)
        total += len(content)
        if total > MAX_BYTES:
            raise ValueError('Input package too large')
        snapshots[name] = content
    if not isinstance(manifest['source_files'], dict) or len(manifest['source_files']) > 128:
        raise ValueError('Invalid provenance inventory')
    sources = {}
    for name, entry in manifest['source_files'].items():
        if not isinstance(name, str) or not name or len(name) > 512 or '\x00' in name:
            raise ValueError('Invalid provenance identifier')
        content = pinned(entry, 64 * 1024 * 1024)
        total += len(content)
        if total > MAX_BYTES:
            raise ValueError('Input package too large')
        sources[name] = content
    if not set(COMMON).issubset(snapshots):
        raise ValueError('Missing report data')
    context_raw = pinned(manifest['context'], 128 * 1024)
    expected_raw = pinned(manifest['expected'], 128 * 1024)
    if total + len(context_raw) + len(expected_raw) > MAX_BYTES:
        raise ValueError('Input package too large')
    context, expected = load_json(context_raw), load_json(expected_raw)
    bounded(context); bounded(expected)
    exact(context, REPORTS)
    context_keys = {
        'thermal': ('owner_use', 'winter_observation', 'existing_pipe_html', 'existing_pipe_canvas', 'partition_location', 'purchase_record',
                    'footprint_observation', 'heater_placement', 'heater_air_arrangement'),
        'improvement': ('owner_use_html', 'owner_use_canvas', 'stock_html', 'stock_comparison', 'stock_canvas', 'stock_heading', 'network_note')}
    for kind, values in context.items():
        exact(values, context_keys[kind])
        if not isinstance(values, dict) or any(not isinstance(k, str) or not isinstance(v, str)
                or len(v) > 8192 or any(ord(c) < 32 for c in v) for k, v in values.items()):
            raise ValueError('Invalid report narrative')
    exact(expected, ('heater_floor_point_xyz_m', 'loop_geometry_m', 'loop_planning_cut_m',
                     'collector_planning_cut_total_m', 'common_pair_planning_cut_m',
                     'room_routes', 'rooms', 'forbidden_text'))
    point = expected['heater_floor_point_xyz_m']
    if not isinstance(point, list) or len(point) != 3:
        raise ValueError('Invalid expected point')
    for value in point + [expected[k] for k in ('loop_geometry_m', 'loop_planning_cut_m',
            'collector_planning_cut_total_m', 'common_pair_planning_cut_m')]:
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError('Invalid expected geometry')
    if any(type(expected[k]) is not int or not 1 <= expected[k] <= 1000 for k in ('room_routes', 'rooms')):
        raise ValueError('Invalid expected count')
    if (not isinstance(expected['forbidden_text'], list) or len(expected['forbidden_text']) > 100
            or any(not isinstance(x, str) or not x or len(x) > 200 for x in expected['forbidden_text'])):
        raise ValueError('Invalid excluded text')
    # All source references must bind bytes, including sources not shipped as attachments.
    for name in COMMON:
        value = load_json(snapshots[name]); bounded(value)
        if not isinstance(value, dict) or not isinstance(value.get('source_sha256', {}), dict):
            raise ValueError('Invalid model provenance')
        for source, sha in value.get('source_sha256', {}).items():
            if source not in sources or not isinstance(sha, str) or not re.fullmatch('[0-9a-f]{64}', sha):
                raise ValueError('Missing provenance source binding')
    return snapshots, sources, tuple(attachments), context, expected, {
        'manifest_sha256': pin, 'context_sha256': digest(context_raw),
        'expected_sha256': digest(expected_raw),
        'file_sha256': {name: digest(value) for name, value in snapshots.items()},
        'provenance_source_sha256': {name: digest(value) for name, value in sources.items()},
        'directory_membership': manifest['directories']}


class ReportPath:
    """Path-shaped access to a frozen logical namespace, never the host filesystem."""
    def __init__(self, owner, name=''):
        self.owner, self.name = owner, name

    def __truediv__(self, other):
        if not isinstance(other, str) or other.startswith('/') or '\\' in other:
            raise ValueError('Invalid logical path')
        joined = posixpath.normpath(posixpath.join(self.name, other))
        logical(joined)
        return ReportPath(self.owner, joined)

    @property
    def parent(self):
        return ReportPath(self.owner, posixpath.dirname(self.name))

    def read_bytes(self):
        if not self.exists_file():
            raise ValueError('Missing frozen report input')
        return self.owner.generated.get(self.name, self.owner.files.get(self.name))

    def exists_file(self):
        return self.name in self.owner.generated or self.name in self.owner.files

    def read_text(self):
        return self.read_bytes().decode('utf-8')

    def open(self):
        return io.StringIO(self.read_text())

    def exists(self):
        return self.exists_file() or any(name.startswith(self.name + '/') for name in self.owner.files)

    def write_text(self, value):
        if self.name not in self.owner.allowed or self.name in self.owner.generated:
            raise ValueError('Unexpected or duplicate report output')
        raw = value.encode('utf-8')
        if len(raw) > 16 * 1024 * 1024:
            raise ValueError('Report output too large')
        self.owner.generated[self.name] = raw

    def __str__(self):
        # URL-encode path components before use inside the preserved JSX link template.
        return quote(str(self.owner.presentation_root), safe='/') + ('/' + self.name if self.name else '')


class ReportFiles:
    def __init__(self, files, context, expected, kind, presentation_root, verification=False, sources=None):
        self.files = dict(files)
        self.sources = dict(sources or {})
        self.context, self.expected = context[kind], expected
        self.generated = {}
        self.presentation_root = Path(os.path.abspath(presentation_root))
        self.allowed = ((f'exports/{kind}-study-verification.json',) if verification else
                        (f'{kind}-study.html', f'{kind}-study.canvas.tsx'))
        self.root = ReportPath(self)

    def context_text(self, key):
        return self.context[key]

    def source_bytes(self, reference):
        # A provenance key is opaque, not a host path or traversable report path.
        return self.sources[reference]

    def interpolate(self, template, replacements, jsx=False):
        def substitute(match):
            token = match.group(0)
            if token.startswith('__CONTEXT_'):
                value = self.context[token[10:-2]]
                return ('{' + json.dumps(value).replace('<', '\\u003c') + '}') if jsx else html.escape(value)
            return replacements[token]
        return re.sub(r'__(?:[A-Z][A-Z0-9_]*|CONTEXT_[a-z0-9_]+)__', substitute, template)



def check_links(files):
    class Links(HTMLParser):
        def __init__(self):
            super().__init__(); self.values = []
        def handle_starttag(self, tag, attrs):
            self.values.extend(v for k, v in attrs if k in ('href', 'src', 'xlink:href') and v)
    for name, raw in files.items():
        suffix = PurePosixPath(name).suffix
        if suffix not in ('.html', '.md', '.svg', '.css'):
            continue
        text = raw.decode('utf-8')
        if suffix == '.md':
            values = re.findall(r'\]\(([^)]+)\)', text)
        else:
            parser = Links(); parser.feed(text); values = parser.values
        for value in values:
            parsed = urlsplit(value)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            path = unquote(parsed.path)
            if path.startswith('/') or '\\' in path:
                raise ValueError('Attachment link escapes package')
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
            logical(target)
            if target not in files and not any(n.startswith(target + '/') for n in files):
                raise ValueError('Attachment link is not enumerated')

def source_hashes(kind):
    names = (f'build_{kind}_study.py', f'verify_{kind}_study.py',
             'thermal_report_inputs.py', 'thermal_report_bundle.py', 'private_io.py')
    return {name: digest(read_regular(ROOT / 'scripts' / name, 1024 * 1024)) for name in names}


def execute(kind, callback, path, pin, output, verification=False, report_root=None):
    if not __debug__ or kind not in REPORTS:
        raise ValueError('Report assertions must be enabled')
    files, sources, attachments, context, expected, inputs = load_inputs(path, pin)
    before = source_hashes(kind)
    package = ReportFiles(files, context, expected, kind, report_root if verification else output, verification, sources)
    if verification:
        # A current verification also binds the exact HTML/Canvas to the current builder.
        import importlib
        builder = importlib.import_module(f'build_{kind}_study').build
        comparison = ReportFiles(files, context, expected, kind, report_root, sources=sources)
        builder(comparison)
        for name, value in comparison.generated.items():
            if files.get(name) != value:
                raise ValueError('Report does not match current renderer and inputs')
    callback(package)
    if source_hashes(kind) != before or set(package.generated) != set(package.allowed):
        raise ValueError('Changed source or incomplete report output')
    receipt = {'schema': 'house-fiber-atlas.thermal-report-execution.v1', 'report': kind,
               'operation': 'verify' if verification else 'build', 'inputs': inputs,
               'source_sha256': before, 'fresh_output_sha256': {n: digest(b) for n, b in package.generated.items()},
               'scope': 'Current assertions passed; not physical commissioning.' if verification else
                        'Fresh rendering only. Historical source hashes and attachment receipts are not refreshed.'}
    outputs = {}
    if not verification:
        for name in sorted(set(attachments) | set(RECEIPTS)):
            if name in RECEIPTS:
                outputs['historical/' + name] = files[name]
                outputs[name] = encode({'status': 'pending', 'scope': 'Historical receipt is separately archived; no current verification.'})
            else:
                outputs[name] = files[name]
        outputs['historical/attachment-provenance.json'] = encode({
            'scope': 'Verbatim private historical attachments; not fresh model or field evidence.',
            'sha256': {name: digest(files[name]) for name in attachments},
            'historical_receipt_sha256': {name: digest(files[name]) for name in RECEIPTS},
            'fresh_replacements': list(package.generated)})
    outputs.update(package.generated)
    if not verification:
        check_links(outputs)
    outputs['thermal-report-execution.json'] = encode(receipt)
    write_bundle(output, outputs, tuple(outputs))
    return receipt


def run(kind, callback, verification=False):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', required=True, type=Path)
    parser.add_argument('--inputs-sha256', required=True)
    parser.add_argument('--output', required=True, type=Path)
    if verification:
        parser.add_argument('--report-root', required=True, type=Path,
                            help='Original presentation output path; no files are read from this path')
    args = parser.parse_args()
    try:
        receipt = execute(kind, callback, args.inputs, args.inputs_sha256, args.output,
                          verification, args.report_root if verification else None)
    except (OSError, ValueError, TypeError, LookupError, OverflowError, RecursionError, AssertionError):
        parser.exit(1, 'Report operation failed: check pinned private inputs, source freshness and new output path.\n')
    print(json.dumps({'operation': receipt['operation'], 'fresh_outputs': len(receipt['fresh_output_sha256'])}))
