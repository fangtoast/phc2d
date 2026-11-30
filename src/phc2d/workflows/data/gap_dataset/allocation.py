"""Command-line allocation of verified cells within frozen splits.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from phc2d.data.gap_frequency_assignment import assign


def balanced_assignment_main():
    parser = argparse.ArgumentParser(description='Assign unique verified cells to equal per-band quotas within frozen splits.')
    parser.add_argument("--records", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--train", type=int, default=800)
    parser.add_argument("--validation", type=int, default=100)
    parser.add_argument("--test", type=int, default=100)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    records = json.loads(args.records.read_text(encoding="utf8"))
    result = assign(records, {"train": args.train, "validation": args.validation, "test": args.test})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps({"complete": result["complete"], "splits": result["splits"]}))
