"""Three legacy renderers with explicit private snapshots and an exclusive output bundle.

The renderer does not generate or approve model results. Historical attestations
remain unchanged; the execution receipt describes only this rendering operation.
"""
import argparse
import contextlib
import fnmatch
import hashlib
from html import escape
import io
import json
import os
from pathlib import Path, PurePosixPath
import re

from private_io import ROOT, encode, load_json, read_regular
from render_radio_inputs import validate_geometry
from thermal_layout_inputs import exact
from thermal_report_bundle import write_bundle
from thermal_report_inputs import check_links, logical

MAX_BYTES = 128 * 1024 * 1024
RECEIPT = 'legacy-atlas-execution.json'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned(entry, limit):
    exact(entry, ('path', 'sha256'))
    if (not isinstance(entry['path'], str) or not Path(entry['path']).is_absolute()
            or not isinstance(entry['sha256'], str) or not re.fullmatch('[0-9a-f]{64}', entry['sha256'])):
        raise ValueError('Invalid pinned input')
    raw = read_regular(entry['path'], limit)
    if digest(raw) != entry['sha256']:
        raise ValueError('Input digest mismatch')
    return raw


def document(path, pin, limit):
    return load_json(pinned({'path': str(path), 'sha256': pin}, limit))


def contract():
    return load_json(read_regular(ROOT / 'scripts/legacy_atlas_contracts.json', 256 * 1024))


def validate_expected(data, expected):
    exact(expected, ('endpoint_ids', 'candidate_ids', 'camera_ids', 'radio_names',
                     'dual_pair_count', 'balanced_scenario_count'))
    design = data['data/design.json']
    collections = {
        'endpoint_ids': [x['id'] for x in design['endpoints']],
        'candidate_ids': [x['id'] for x in design['candidates']],
        'camera_ids': [x['id'] for x in design['endpoints'] if x['kind'] == 'camera'],
        'radio_names': [x['ap_name'] for x in data['source/mist-radio-snapshot.json']['access_points']],
    }
    for name, actual in collections.items():
        supplied = expected[name]
        if (not isinstance(supplied, list) or not supplied or len(supplied) > 256
                or any(not isinstance(x, str) or not x or len(x) > 128 for x in supplied)
                or len(set(supplied)) != len(supplied) or sorted(actual) != sorted(supplied)):
            raise ValueError('Independent inventory mismatch')
    for key, actual in (
            ('dual_pair_count', len(data['data/dual-results.json']['pairs'])),
            ('balanced_scenario_count', len(data['data/dual-balanced-alternatives.json']['scenarios']))):
        if type(expected[key]) is not int or not 1 <= expected[key] <= 10000 or expected[key] != actual:
            raise ValueError('Independent scenario count mismatch')


def load_inputs(path, pin, approval_path, approval_pin):
    spec = contract()
    manifest = document(path, pin, 512 * 1024)
    approval = document(approval_path, approval_pin, 512 * 1024)
    exact(manifest, ('schema', 'files', 'attachments', 'context'))
    exact(approval, ('schema', 'file_sha256', 'context_sha256', 'attachments', 'expected'))
    if (manifest['schema'] != 'house-fiber-atlas.legacy-atlas-inputs.v1'
            or approval['schema'] != 'house-fiber-atlas.legacy-atlas-approval.v1'):
        raise ValueError('Wrong input or approval scope')
    files = manifest['files']
    if not isinstance(files, dict) or not 1 <= len(files) <= 256:
        raise ValueError('Input count limit')
    exact(approval['file_sha256'], files)
    if not set(spec['required_inputs'] + spec['historical_receipts']).issubset(files):
        raise ValueError('Missing required input role')
    attachments = manifest['attachments']
    if (not isinstance(attachments, list) or any(not isinstance(n, str) for n in attachments)
            or len(attachments) != len(set(attachments)) or not set(attachments).issubset(files)
            or attachments != approval['attachments']):
        raise ValueError('Attachment approval mismatch')
    snapshots = {}; total = 0
    for name, entry in files.items():
        logical(name)
        if name.startswith('historical/') or name == RECEIPT:
            raise ValueError('Reserved output name')
        if not isinstance(entry, dict) or entry.get('sha256') != approval['file_sha256'][name]:
            raise ValueError('Input not independently approved')
        content = pinned(entry, 32 * 1024 * 1024)
        total += len(content)
        if total > MAX_BYTES:
            raise ValueError('Input package byte limit')
        if b'__LAC_' in content:
            raise ValueError('Reserved template marker in input')
        snapshots[name] = content
    if not isinstance(manifest['context'], dict) or manifest['context'].get('sha256') != approval['context_sha256']:
        raise ValueError('Context not independently approved')
    raw = pinned(manifest['context'], 256 * 1024)
    if total + len(raw) > MAX_BYTES:
        raise ValueError('Input package byte limit')
    context = load_json(raw); exact(context, spec['context'])
    for key, value in context.items():
        if (not isinstance(value, str) or not value or len(value) > 8192
                or any(ord(c) < 32 for c in value)):
            raise ValueError('Invalid context text')
    models = {n: load_json(snapshots[n]) for n in spec['required_inputs'] if n.endswith('.json')}
    validate_geometry(models)
    validate_expected(models, approval['expected'])
    return spec, snapshots, context, tuple(attachments), {
        'inputs_sha256': pin, 'approval_sha256': approval_pin,
        'context_sha256': digest(raw),
        'file_sha256': {n: digest(b) for n, b in snapshots.items()},
        'attachments': attachments,
    }


def js_quote(value, quote):
    return (quote + value.replace('\\', '\\\\').replace(quote, '\\' + quote)
            .replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
            .replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029') + quote)


def embedded_text(value):
    # Preserve trusted markup fragments, but do not terminate the enclosing script.
    return re.sub(r'</script', lambda m: '<\\/' + m.group(0)[2:], value, flags=re.I)


def markup_quote(value, quote):
    return embedded_text(quote + value.replace('\\', '\\\\').replace(quote, '\\' + quote)
                         .replace('\u2028', '\\u2028').replace('\u2029', '\\u2029') + quote)


class InputPath:
    """A finite, in-memory file namespace, not a filesystem path."""
    def __init__(self, owner, name=''):
        self.owner, self.value = owner, name

    def __truediv__(self, name):
        if not isinstance(name, str):
            raise ValueError('Invalid logical path')
        logical(name)
        joined = self.value + '/' + name if self.value else name
        logical(joined)
        return InputPath(self.owner, joined)

    @property
    def name(self):
        return PurePosixPath(self.value).name

    @property
    def stem(self):
        return PurePosixPath(self.value).stem

    def exists(self):
        return self.value in self.owner.files or self.value in self.owner.generated

    def read_bytes(self):
        return self.owner.generated.get(self.value, self.owner.files.get(self.value)) or self._empty()

    def _empty(self):
        if self.value in self.owner.files or self.value in self.owner.generated:
            return b''
        raise ValueError('Missing frozen input role')

    def read_text(self):
        return self.read_bytes().decode('utf-8')

    def open(self):
        return io.StringIO(self.read_text())

    def glob(self, pattern):
        if pattern != '*.svg':
            raise ValueError('Undeclared directory query')
        prefix = self.value + '/'
        return [InputPath(self.owner, n) for n in sorted(self.owner.files)
                if n.startswith(prefix) and '/' not in n[len(prefix):]
                and fnmatch.fnmatchcase(n[len(prefix):], pattern)]

    def __lt__(self, other):
        return self.value < other.value

    def write_text(self, value):
        if self.value not in self.owner.spec['products'] or self.value in self.owner.generated:
            raise ValueError('Unexpected or duplicate renderer output')
        raw = value.encode('utf-8')
        if len(raw) > 16 * 1024 * 1024:
            raise ValueError('Renderer output byte limit')
        self.owner.generated[self.value] = raw


class Inputs:
    def __init__(self, spec, files, context):
        self.spec, self.files, self.context = spec, files, context
        self.generated = {}
        self.root = InputPath(self)

    def interpolate(self, template, replacements):
        def replace(match):
            token = match.group(0)
            if not token.startswith('__LAC_'):
                if token not in replacements:
                    raise ValueError('Missing dynamic template field')
                return replacements[token]
            key = token[6:-2]
            value = self.context[key]; kind = self.spec['context'][key]
            if kind.startswith(('jsx-attr', 'html-attr')):
                quote = kind[-1]
                return quote + escape(value, quote=True) + quote
            if kind == 'js-template':
                return embedded_text(value.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${'))
            if kind.startswith('js-markup'):
                return markup_quote(value, kind[-1])
            if kind.startswith('js') and kind != 'jsx':
                return js_quote(value, kind[2:])
            # Text nodes only, never HTML attributes or markup. Preserve ampersand
            # spelling from original text; escaped entities are still text nodes.
            value = value.replace('<', '&lt;').replace('>', '&gt;')
            return value.replace('{', '&#123;').replace('}', '&#125;') if kind == 'jsx' else value
        return re.sub(r'__LAC_[a-z0-9_]+?__|__[A-Z][A-Z0-9_]*?__', replace, template)


def source_snapshot():
    names = ('build_atlas.py', 'build_dual_atlas.py', 'build_deep_review.py',
             'legacy_atlas_inputs.py', 'legacy_atlas_contracts.json', 'private_io.py',
             'thermal_report_bundle.py', 'thermal_report_inputs.py',
             'render_radio_inputs.py', 'thermal_figure_inputs.py', 'thermal_layout_inputs.py')
    return {n: read_regular(ROOT/'scripts'/n, 1024*1024) for n in names}


def execute(build, path, pin, approval_path, approval_pin, output):
    if not __debug__:
        raise ValueError('Renderer assertions must remain enabled')
    spec, files, context, attachments, binding = load_inputs(path, pin, approval_path, approval_pin)
    source = source_snapshot(); namespace = Inputs(spec, files, context)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        build(namespace)
    if set(namespace.generated) != set(spec['products']) or source != source_snapshot():
        raise ValueError('Incomplete render or changed source')
    outputs = {n: files[n] for n in attachments if n not in spec['products']}
    for n in spec['historical_receipts']:
        outputs['historical/'+n] = files[n]
        outputs[n] = encode({'status': 'pending', 'scope': 'Historical receipt preserved separately. No current verification was performed by this renderer.'})
    outputs.update(namespace.generated)
    outputs['historical/attachment-provenance.json'] = encode({
        'scope': 'Preserved private attachments are historical inputs, not newly generated model evidence.',
        'sha256': {n: digest(files[n]) for n in attachments},
        'historical_receipts': {n: digest(files[n]) for n in spec['historical_receipts']},
        'fresh_products': spec['products'],
    })
    check_links(outputs)
    receipt = {'schema': 'house-fiber-atlas.legacy-atlas-execution.v1', 'inputs': binding,
               'source_sha256': {n: digest(b) for n, b in source.items()},
               'fresh_output_sha256': {n: digest(b) for n, b in namespace.generated.items()},
               'scope': 'Fresh rendering only. Original model attestations remain unchanged; no historical pipeline, global Canvas or physical commissioning qualification.'}
    outputs[RECEIPT] = encode(receipt)
    write_bundle(output, outputs, outputs)
    return receipt


def run(build):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', required=True, type=Path)
    parser.add_argument('--inputs-sha256', required=True)
    parser.add_argument('--approval', required=True, type=Path)
    parser.add_argument('--approval-sha256', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        result = execute(build, args.inputs, args.inputs_sha256, args.approval, args.approval_sha256, args.output)
    except (OSError, ValueError, TypeError, LookupError, OverflowError, RecursionError, AssertionError, StopIteration):
        parser.exit(1, 'Atlas rendering failed: check approved private inputs, source freshness and a new output directory.\n')
    print(json.dumps({'fresh_outputs': len(result['fresh_output_sha256'])}))
