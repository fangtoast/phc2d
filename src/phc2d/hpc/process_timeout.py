"""Independent time limit for a budgeted diffusion-demo process group.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import time


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command and args.command[0] == "--" else args.command
    if not command or args.timeout <= 0:
        parser.error("a command and positive timeout are required")
    started = time.monotonic()
    child = subprocess.Popen(command, start_new_session=True)
    try:
        result = child.wait(timeout=args.timeout)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGKILL)
        child.wait()
        result = -signal.SIGKILL
    receipt = {"exit_code": result, "elapsed_seconds": time.monotonic() - started}
    temporary = args.receipt.with_suffix(".tmp")
    temporary.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    temporary.replace(args.receipt)


if __name__ == "__main__":
    main()
