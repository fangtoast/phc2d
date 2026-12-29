"""Pack the complete pooled timing comparison without invoking any acquisition code."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .verify_timing import PIN, cases, digest, expected_files, read

HERE = Path(__file__).resolve().parent


def inputs(run):
    if digest(run / "lock.json") != PIN:
        raise ValueError("unknown run")
    pins = read(run / "lock.json")
    paths = {name: run / name for name in ("lock.json", "roster.json")}
    for name in ("observations.npz", "transfer.npz", "traces.json"):
        (path,) = [Path(k) for k in pins if Path(k).name == name]
        paths[name] = path
    return {name: path.read_bytes() for name, path in paths.items()}


def require_complete(run):
    if any((run / marker).exists() for marker in ("STOP.json", "PAUSE")):
        raise ValueError("stopped run")
    if not (run / "results.json").is_file() or len(list(run.glob("case_*"))) != 78:
        raise ValueError("incomplete run")
    if read(run / "start.json")["lock"] != PIN or read(run / "run.meta.json")["lock"] != PIN:
        raise ValueError("wrong measurement lock")


def build(run, dest):
    require_complete(run)
    files = inputs(run)
    for key, h in read(run / "lock.json").items():
        if digest(Path(key)) != h:
            raise ValueError(f"changed input {key}")
    # Keep the lock binding, omit process IDs and absolute start times.
    files["start.json"] = json.dumps(dict(lock=PIN)).encode()
    for name, src in (("README.md", "TIMING.md.in"), ("verify.py", "verify_timing.py")):
        files[name] = (HERE / src).read_bytes().replace(b"\r\n", b"\n")
    for name in expected_files() - files.keys():
        files[name] = (run / name).read_bytes()
    files["SHA256SUMS"] = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    ).encode("ascii")
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        for name, data in sorted(files.items()):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data, compress_type=ZIP_DEFLATED)
    with TemporaryDirectory() as tmp:
        with ZipFile(buf) as z:
            assert z.testzip() is None
            z.extractall(tmp)
        subprocess.run([sys.executable, "-I", "verify.py"], cwd=tmp, check=True)
    require_complete(run)
    with dest.open("xb") as f:
        f.write(buf.getvalue())
    print("Verified ZIP", digest(dest))


def preflight(run):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, data in inputs(run).items():
            (root / name).write_bytes(data)
        cases(root)
    print("PASS frozen roster and all 156 reference choices. No timing data read.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check-inputs", action="store_true")
    action.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.check_inputs:
        preflight(args.run)
    else:
        build(args.run, args.output)
