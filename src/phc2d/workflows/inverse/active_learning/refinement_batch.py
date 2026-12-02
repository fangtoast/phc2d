"""Run independently resumable MPB refinements concurrently in one allocation."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


def run(inputs: Path, output: Path, *, start: int, stop: int, workers: int,
        lower_band: int | None, frequency: float | None) -> dict:
    manifest = json.loads((inputs / "manifest.json").read_text(encoding="utf8"))
    rows = manifest["candidates"]
    if not 0 <= start < stop <= len(rows) or workers < 1:
        raise ValueError("invalid candidate range or worker count")
    mixed = lower_band is None and frequency is None
    if (lower_band is None) != (frequency is None):
        raise ValueError("band and frequency must both be provided or both be omitted")
    if not mixed and manifest["lower_band"] != lower_band:
        raise ValueError("candidate band differs from refinement")
    for index in range(start, stop):
        mask = np.load(inputs / f"candidate_{index:04d}.npy", allow_pickle=False)
        if (rows[index]["index"] != index or mask.dtype != np.uint8 or mask.ndim != 2
                or not np.isin(mask, (0, 1)).all()
                or hashlib.sha256(np.ascontiguousarray(mask).tobytes()).hexdigest() != rows[index]["mask_sha256"]):
            raise ValueError(f"candidate {index} mask identity mismatch")
        if mixed and (int(rows[index]['lower_band']) < 1 or not rows[index]['frequencies']
                      or not np.isfinite(rows[index]['frequencies']).all()):
            raise ValueError(f"candidate {index} band or frequency invalid")
    output.mkdir(parents=True, exist_ok=True)
    cached = {}
    cache_file = output / 'dense_cache.json'
    if cache_file.is_file():
        cache = json.loads(cache_file.read_text(encoding='utf8'))
        manifest_hash = hashlib.sha256((inputs / 'manifest.json').read_bytes()).hexdigest()
        if cache.get('current_manifest_sha256') != manifest_hash:
            raise ValueError('dense cache belongs to a different input manifest')
        for item in cache['reused']:
            index = item['index']
            if index in cached or not 0 <= index < len(rows):
                raise ValueError('invalid cached dense candidate index')
            folder = output / f'candidate_{index:04d}'
            identity_path, result_path = folder / 'identity.json', folder / 'refinement.json'
            if (hashlib.sha256(identity_path.read_bytes()).hexdigest() != item['prior_identity_sha256']
                    or hashlib.sha256(result_path.read_bytes()).hexdigest() != item['prior_result_sha256']):
                raise ValueError('cached dense result identity changed')
            identity = json.loads(identity_path.read_text(encoding='utf8'))
            row = rows[index]
            if (identity['mask_sha256'] != row['mask_sha256'] or identity['lower_band'] != row['lower_band']
                    or identity['frequency'] != row['frequencies'][0]):
                raise ValueError('cached dense candidate differs from the frozen input')
            cached[index] = True

    def run_candidate(index):
        candidate = rows[index]
        if candidate["index"] != index:
            raise ValueError("candidate manifest ordering differs")
        if index in cached:
            return {"index": index, "exit_code": 0, "status": "completed", "reused": True}
        name = f"candidate_{index:04d}"
        destination = output / name
        command = [sys.executable, "-u", "-m", "phc2d.replay.generated_masks", "refine",
                   "--mask", str(inputs / f"{name}.npy"), "--output", str(destination),
                   "--lower-band", str(candidate['lower_band'] if mixed else lower_band),
                   "--frequency", str(candidate['frequencies'][0] if mixed else frequency),
                   "--base-resolution", "128", "--resolution-levels", "160", "192",
                   "--grid-sides", "9", "17", "25", "33", "--fine-sampling-gate"]
        with (output / f"{name}.log").open("a", encoding="utf8") as stream:
            proc = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, check=False)
        return {"index": index, "exit_code": proc.returncode,
                "status": "completed" if proc.returncode == 0 else "failed"}

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(workers, stop - start)) as executor:
        futures = [executor.submit(run_candidate, i) for i in range(start, stop)]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
            partial = output / f"pack_{start:04d}_{stop:04d}.partial.json"
            pending = partial.with_suffix(".tmp")
            pending.write_text(json.dumps(sorted(results, key=lambda x: x["index"]), indent=2), encoding="utf8")
            pending.replace(partial)
    result = {"start": start, "stop": stop, "workers": workers,
              "candidates": sorted(results, key=lambda x: x["index"])}
    (output / f"pack_{start:04d}_{stop:04d}.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--stop", type=int, required=True)
    parser.add_argument("--workers", type=int, required=True)
    parser.add_argument("--lower-band", type=int)
    parser.add_argument("--frequency", type=float)
    args = parser.parse_args()
    result = run(args.inputs, args.output, start=args.start, stop=args.stop,
                 workers=args.workers, lower_band=args.lower_band, frequency=args.frequency)
    if any(row["status"] != "completed" for row in result["candidates"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
