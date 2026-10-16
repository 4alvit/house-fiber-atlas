"""Extract allowlisted radio evidence from saved Mist pages without executing HTML.

Usage: python scripts/import_mist_radios.py --manifest /private/import.json --output /private/new-snapshot
Exported evidence remains private: portal names and descriptions can identify a site.
"""
import argparse
import hashlib
import json
import os
import re
from datetime import date
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path

from private_io import encode, load_json, read_regular, write_outputs

MAX_ARCHIVE_BYTES = 16 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_ARCHIVES = 32


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.lines = []

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'svg'):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'svg'):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.lines.append(data.strip())


def after(lines, label):
    return lines[lines.index(label) + 1]


def section(lines, start, end):
    return lines[lines.index(start):lines.index(end)]


def number(text):
    return float(re.match(r'[-+]?\d+(?:\.\d+)?', text)[0])


def parse_archive(path, raw=None):
    raw = read_regular(path, MAX_ARCHIVE_BYTES) if raw is None else raw
    message = BytesParser(policy=policy.default).parsebytes(raw)
    html = next(p.get_content() for p in message.walk() if p.get_content_type() == 'text/html')
    parser = VisibleText()
    parser.feed(html)
    lines = parser.lines
    config24 = section(lines, 'Dual Band Radio Config', 'Dual Band Radio Statistics')
    stats24 = section(lines, 'Dual Band Radio Statistics', '5 GHz Configuration')
    config5 = section(lines, '5 GHz Configuration', '5 GHz Statistics')
    stats5 = section(lines, '5 GHz Statistics', 'AeroScout & CenTrak')
    bonded = stats5[stats5.index('Channel') + 1:stats5.index('Power')]
    channels5 = [int(n) for n in re.findall(r'\d+', ' '.join(bonded))]
    primary5 = int(number(after(config5, 'Channel')))
    if not (
        len(channels5) == 4 and primary5 in channels5
        and all(b - a == 4 for a, b in zip(channels5, channels5[1:]))
        and after(config24, 'Band') == '2.4 GHz'
        and after(config24, 'Channel') == after(stats24, 'Channel')
        and number(after(config24, 'Channel Width')) == number(after(stats24, 'Channel Width')) == 20
        and number(after(config5, 'Channel Width')) == number(after(stats5, 'Channel Width')) == 80
    ):
        raise ValueError('Inconsistent or unsupported radio snapshot')
    props = section(lines, 'Properties', 'Capabilities')
    power = section(lines, 'Power Mode', 'Status')
    return {
        'archive': path.name,
        'archive_sha256': hashlib.sha256(raw).hexdigest(),
        'captured_at': parsedate_to_datetime(message['Date']).isoformat(),
        'ap_name': after(lines, 'Access Points :'),
        'model': after(props, 'Model'),
        'firmware': after(props, 'Version'),
        'portal_location': after(props, 'Location'),
        'design_endpoint_id': None,
        'room_assignment_status': 'Not established by this archive; AP0..AP4 are not design IDs A1..A5.',
        'connected_switch': {
            'name': after(lines, 'Switch Name'),
            'description': after(lines, 'Switch Description'),
            'port': after(lines, 'Port ID'),
            'scope': 'Observed at capture time, not the proposed final port assignment.'
        },
        'power': {
            'source': after(power, 'Power Source'),
            'allocated_w': number(after(power, 'Power Allocated')),
            'requested_w': number(after(power, 'Power Requested')),
            'required_w': number(after(power, 'Power Required')),
            'operating_mode': after(power, 'Operating Mode'),
            'actual_consumption_w': None
        },
        'radio24': {
            'enabled': after(config24, 'Enable') == 'Yes',
            'primary_channel': int(after(config24, 'Channel')),
            'width_mhz': 20,
            'configured_power': after(config24, 'Power'),
            'statistics_power_dbm_per_chain': number(after(stats24, 'Power')),
            'clients_at_capture': int(after(stats24, 'No. Clients'))
        },
        'radio5': {
            'enabled': after(config5, 'Enable') == 'Yes',
            'primary_channel': primary5,
            'width_mhz': 80,
            'bonded_20mhz_channels': channels5,
            'dfs_label_present': '(dfs)' in after(config5, 'Channel'),
            'configured_power_dbm_per_chain': number(after(config5, 'Power')),
            'statistics_power_dbm_per_chain': number(after(stats5, 'Power')),
            'clients_at_capture': int(after(stats5, 'No. Clients'))
        }
    }


def import_radios(manifest_path, output):
    """Import an explicitly ordered private inventory into an exclusive directory."""
    manifest_path = Path(manifest_path).absolute()
    manifest_bytes = read_regular(manifest_path, 64 * 1024)
    manifest = load_json(manifest_bytes)
    if not isinstance(manifest, dict) or set(manifest) != {'review_date', 'archives'}:
        raise ValueError('Expected review_date and archives')
    review_date = manifest['review_date']
    if not isinstance(review_date, str) or date.fromisoformat(review_date).isoformat() != review_date:
        raise ValueError('Expected an ISO review date')
    archives = manifest['archives']
    if not isinstance(archives, list) or not 1 <= len(archives) <= MAX_ARCHIVES:
        raise ValueError('Expected a bounded nonempty archive list')
    paths, names, rows = set(), set(), []
    total = 0
    for item in archives:
        if not isinstance(item, dict) or set(item) != {'path', 'expected_ap_name'}:
            raise ValueError('Expected archive path and expected_ap_name')
        if not all(isinstance(value, str) and value.strip() for value in item.values()):
            raise ValueError('Archive path and expected identity must be nonempty strings')
        path = Path(item['path'])
        if not path.is_absolute():
            path = manifest_path.parent / path
        # abspath normalizes lexical aliases; read_regular rejects all symlinks.
        path = Path(os.path.abspath(path))
        if path in paths or item['expected_ap_name'] in names:
            raise ValueError('Duplicate archive path or expected identity')
        paths.add(path)
        names.add(item['expected_ap_name'])
        raw = read_regular(path, min(MAX_ARCHIVE_BYTES, MAX_TOTAL_BYTES - total))
        total += len(raw)
        row = parse_archive(path, raw)
        if row['ap_name'] != item['expected_ap_name']:
            raise ValueError('Archive identity differs from the reviewed manifest')
        rows.append(row)
    report = {
        'schema': 'house-fiber-atlas.mist-radio-evidence.v1',
        'review_date': review_date,
        'provenance': 'User-supplied MHTML archives. Configuration fields and radio statistics preserved separately. Not a live query.',
        'redaction': 'Field allowlist only, not publication clearance. Portal names, locations, descriptions and archive names remain private operator evidence and require separate review before sharing.',
        'access_points': rows,
        'power_notation': 'Mist GUI/API transmit power is per Tx chain, not EIRP or electrical consumption.',
        'power_difference_cause': 'Not established by these archives; do not infer a cause from configuration/statistics differences alone.',
        'sources': [
            {'title': 'Juniper: transmit power notation', 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/mist-power-notation.html'},
            {'title': 'Juniper: RRM and DFS behavior', 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html'},
            {'title': 'Juniper: PoE requirements and Power Mode fields', 'url': 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/ap-poe-requirements.html'}
        ]
    }
    # Keep the legacy report serialization; only provenance/privacy metadata changes.
    report_bytes = (json.dumps(report, indent=2, allow_nan=False) + '\n').encode()
    receipt = {'manifest_sha256': hashlib.sha256(manifest_bytes).hexdigest(),
               'archive_count': len(rows),
               'output_sha256': hashlib.sha256(report_bytes).hexdigest()}
    write_outputs(output, {'mist-radio-snapshot.json': report_bytes,
                           'import-receipt.json': encode(receipt)})
    return receipt


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--manifest', type=Path, required=True)
    args.add_argument('--output', type=Path, required=True)
    options = args.parse_args()
    try:
        receipt = import_radios(options.manifest, options.output)
    except (OSError, ValueError, TypeError, KeyError, IndexError, StopIteration, AttributeError, OverflowError):
        args.exit(1, 'Radio import failed: check the private manifest, archives and new output directory.\n')
    print(json.dumps({'archive_count': receipt['archive_count']}))


if __name__ == '__main__':
    main()
