"""Recompute the validation metric for a frozen forward checkpoint."""

from __future__ import annotations

import argparse
import json
from phc2d.forward.evaluation.checkpoint_validation import replay


def main() -> None:
    parser=argparse.ArgumentParser(description='Replay one checkpoint on validation data')
    for name in ('dataset','dataset-sha256','grid-field','checkpoint','checkpoint-sha256',
                 'expected-model','device','output'):
        parser.add_argument('--'+name,required=True)
    parser.add_argument('--tolerance-pct-points',required=True,type=float)
    parser.add_argument('--batch-size',required=True,type=int)
    path = replay(**vars(parser.parse_args()))
    print(path)
    if json.loads(path.read_text(encoding='utf8'))['status'] != 'validation_replay_pass':
        raise SystemExit(1)


if __name__=='__main__':
    main()
