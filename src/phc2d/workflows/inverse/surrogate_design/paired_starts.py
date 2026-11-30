"""Prepare paired initial geometries for surrogate inverse campaigns.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from phc2d.artifacts.verified_json import read_checked_json
from phc2d.data.full_cell_spec import FullCellStructureSpec
from phc2d.workflows.inverse.paired_starts import build_campaign
from phc2d.workflows.inverse.paired_starts import prepare_paired_initials as prepare_paired_initials


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('campaign', 'base', 'source-directory', 'output'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    raw = Path(args.campaign).read_bytes()
    campaign = json.loads(raw)
    base, digest = read_checked_json(args.base, campaign['base_config_sha256'])
    sources = {}
    for entry in campaign['sources']:
        path = Path(args.source_directory) / f"source_{entry['id']:04d}.json"
        source, _ = read_checked_json(path, entry['sha256'])
        sources[entry['id']] = FullCellStructureSpec.from_mapping(source)
    manifest = build_campaign(campaign, base, sources)
    manifest.update(campaign_sha256=hashlib.sha256(raw).hexdigest(), base_config_sha256=digest)
    with Path(args.output).open('x', encoding='utf8') as stream:
        json.dump(manifest, stream, indent=2, allow_nan=False)


if __name__ == '__main__':
    main()
