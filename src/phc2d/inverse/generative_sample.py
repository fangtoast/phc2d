"""Sample EXP-INV-024 checkpoints with matched noise and optional PWE guidance.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

# Preserve the original Python and module CLI entry points.
from phc2d.inverse.generative.checkpoint_sampling import sample_checkpoint


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pairs", type=int, nargs="+", default=(2, 3, 4))
    parser.add_argument("--target-frequencies", type=float, nargs="+", default=(0.47, 0.52, 0.57))
    parser.add_argument("--count", type=int, default=16)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--seed", type=int, default=20261120)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--guidance", choices=("plain", "pwe"), default="plain")
    parser.add_argument("--target-gap", type=float, default=0.0)
    parser.add_argument("--pwe-step-size", type=float, default=0.01)
    parser.add_argument("--save-trajectory", action="store_true")
    args = parser.parse_args()
    print(json.dumps(sample_checkpoint(
        args.checkpoint, args.output, pairs=tuple(args.pairs),
        target_frequencies=tuple(args.target_frequencies), count=args.count,
        batch_size=args.batch_size, seed=args.seed, device_name=args.device,
        guidance=args.guidance, target_gap=args.target_gap,
        pwe_step_size=args.pwe_step_size, save_trajectory=args.save_trajectory,
    ), indent=2))


if __name__ == "__main__":
    main()
