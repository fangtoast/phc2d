"""Build deduplicated MPB requests from a locked paired surrogate campaign.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from phc2d.replay.campaign_request import build_campaign_request


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('lock', 'manifest', 'base', 'output-directory'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    raw_lock, raw_manifest, raw_base = (Path(getattr(args, key)).read_bytes() for key in ('lock', 'manifest', 'base'))
    physical, protocol = build_campaign_request(json.loads(raw_lock), json.loads(raw_manifest), json.loads(raw_base),
        lock_sha256=hashlib.sha256(raw_lock).hexdigest(), manifest_sha256=hashlib.sha256(raw_manifest).hexdigest(),
        base_sha256=hashlib.sha256(raw_base).hexdigest())
    output = Path(args.output_directory)
    output.mkdir(parents=True, exist_ok=False)
    for name, payload in (('manifest.json', physical), ('protocol.json', protocol)):
        (output / name).write_text(json.dumps(payload, indent=2, allow_nan=False), encoding='utf8')


if __name__ == '__main__':
    main()
