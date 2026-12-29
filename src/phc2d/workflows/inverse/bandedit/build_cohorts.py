"""Rebuild the B8 audit from the pinned replay, edge table and perturbation records."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


def pinned(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected input digest for {path.name}")
    return data


def build(core, edges, scenarios, target):
    from io import BytesIO
    here = Path(__file__).resolve().parent
    with zipfile.ZipFile(BytesIO(pinned(core, "a789488d4177f0afb9c2a434afd72e6a92850ea0522872fb89325ab9ef1c9c43"))) as z:
        files = {name.split("/")[-1]:z.read(name) for name in z.namelist()
                 if name.startswith("137/") and name.endswith(".npz")}
    if len(files) != 6:
        raise ValueError("Incomplete cohort")
    with zipfile.ZipFile(BytesIO(pinned(edges, "6d5a2aaf73dbf0d4ff97b0fe5cf831bf51a7bb6e9561c93471b0f0f83118e485"))) as z:
        files.update({f:z.read(f) for f in ("cases.csv", "report.json")})
        files["verify_edges.py"] = z.read("verify.py")
    checks = json.loads(pinned(scenarios/"three_seeds.json",
                               "b1226906b0f711492f70acf90ab9f93bbbe275111c4926d498519a92ac5f5218"))
    panel = {}
    for seed in (20262381, 20262382, 20262383):
        name = ("full256" if seed == 20262381 else f"seed_{seed}")+"/single/results.json"
        for key, item in json.loads(pinned(scenarios.parent/name, checks["hashes"][name])).items():
            if key in panel:
                raise ValueError("Duplicate parent")
            panel[key] = dict(item, seed=seed)
    if set(panel) != {r["id"] for r in checks["records"]}:
        raise ValueError("Scenario cohort mismatch")
    files["scenarios.json"] = json.dumps(panel, indent=2).encode()
    files["verify.py"] = (here/"verify_cohorts.py.in").read_text(encoding="utf-8").encode()
    files["README.md"] = (here/"COHORTS.md.in").read_text(encoding="utf-8").encode()
    files["SHA256SUMS"] = "".join(sha256(v).hexdigest()+"  "+k+"\n" for k, v in sorted(files.items())).encode()
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp)/"cohorts.zip"
        with zipfile.ZipFile(archive, "x") as z:
            for name, data in sorted(files.items()):
                item = zipfile.ZipInfo(name)
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                z.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(archive) as z:
            z.extractall(tmp)
        subprocess.run([sys.executable, "-I", "verify.py"], cwd=tmp, check=True)
        data = archive.read_bytes()
    with target.open("xb") as stream:
        stream.write(data)
    print(target.name, sha256(data).hexdigest())


if __name__ == "__main__":
    build(*(Path(name) for name in sys.argv[1:]))
