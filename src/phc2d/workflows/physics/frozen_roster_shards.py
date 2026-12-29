"""Split a frozen solver roster into verifiable, nonoverlapping shards."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def shard_roster(roster_path, output, *, shard_size=32, preflight_field='band'):
    raw = Path(roster_path).read_bytes()
    source = json.loads(raw)
    rows = source['rows']
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    if (not rows or shard_size < 1 or len({int(row['cell']) for row in rows}) != len(rows)
            or any(preflight_field not in row for row in rows)):
        raise ValueError('invalid frozen solver roster')
    output.mkdir(parents=True)
    shared = {k: v for k, v in source.items() if k != 'rows'}

    def write(name, subset):
        path = output/name
        path.write_text(json.dumps({**shared, 'rows': subset}), encoding='utf8')
        return {'file': name, 'cases': len(subset), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}

    shards = [write(f'shard-{i//shard_size:03d}.json', rows[i:i+shard_size])
              for i in range(0, len(rows), shard_size)]
    examples = {}
    for row in rows:
        examples.setdefault(str(row[preflight_field]), row)
    preflight = write('preflight.json', list(examples.values()))
    manifest = {'source_sha256': hashlib.sha256(raw).hexdigest(), 'cases': len(rows),
                'shards': shards, 'preflight': preflight,
                'preflight_scope': 'throughput only; separate from full solver shards'}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roster', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--shard-size', type=int, default=32)
    parser.add_argument('--preflight-field', default='band')
    args = parser.parse_args()
    print(json.dumps(shard_roster(args.roster, args.output, shard_size=args.shard_size,
                                  preflight_field=args.preflight_field)))


if __name__ == '__main__':
    main()
