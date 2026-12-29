"""Build the offline verification supplement from the eleven pinned research archives."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import runpy
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


SOURCES = {
    "102": "c571a07473425e1893cccc2095e52be13c28745b1cb31709a07a04c77d3c91e9",
    "103": "8e720bfc4b1796bc21feba00ca69eabf7ea158cf890b35fcaf6143d362649388",
    "116": "92dc31cb6bb351ebbf1eeb2b1daeb513928ea0d7d483a3791e1018c773a7de13",
    "137": "ee7f63987d23099fb74266e9626417d8e2f78329806315d0c74f4bfe2ca72814",
    "138": "99f4b884e36c30702306a52e902381ca4e0cb24684ab370cedb7dafbd2187fa9",
    "139": "aa673fa5b9754410944d729d52b4a47b4cc7b9ea403cb417d30bc642d3565777",
    "140": "c9d315c3b28b912070de51f9248d8a2ec629de81349d0b0da4498a4f559a1bc3",
    "141": "5bfd4e900abb64c152e00430efaa1ef2e588bf4b7ca8bbfc6b420f9d12da9650",
    "142": "d2dd621316ec018279dad77c2c975a36a916f61dceedd2976b9d329a70730e74",
    "126-B2": "e2cf4ad58b8ae3b7f7d61791603189fe8fd5402a960c3d6e1269eeb90852972f",
    "136-audit": "abd8e10533753f5d814226c533632cbad37ba452f6cd888ef47f671463ed6526"
}

# Include only inputs needed for the standalone checks. Exclude unrelated documents,
# checkpoints, job logs, source paths and original machine-dependent manifests.
EXTRA = {
    "102": ["decisions.json"],
    "103": ["generated.json", "residual.json", "results.json"],
    "116": ["decisions.json", "plans.json", "results.json"],
    "126-B2": ["endpoints.json", "roster.json"],
    "136-audit": ["history.csv"],
    "137": [],
    "138": ["parts.json"],
    "139": [],
    "140": ["roster.json", "results.json", "run.meta.json"],
    "141": [],
    "142": [],
}


def encoded(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=True)+"\n").encode()


def checksums(files):
    return "".join(f"{sha256(files[k]).hexdigest()}  {k}\n" for k in sorted(files)).encode()


def panel(source, key):
    data = (source/f"EXP-INV-{key}.zip").read_bytes()
    if sha256(data).hexdigest() != SOURCES[key]:
        raise ValueError(f"Archive changed: {key}")
    with ZipFile(BytesIO(data)) as z:
        names = z.namelist()
        if len(set(names)) != len(names) or z.testzip() is not None:
            raise ValueError(f"Invalid source: {key}")
        rules = {"verify.py", *EXTRA[key]}
        if key != "136-audit":
            rules.add("metrics.json")
        if key == "140":
            rules.update(f"{i}_case.json" for i in range(24))
        for name in names:
            if name.endswith((".npz", ".npy", "/stages.json", "/identity.json")):
                rules.add(name)
        files = {k:z.read(k) for k in sorted(rules)}
        if key == "136-audit":
            roster = json.loads(z.read("roster.json"))
            files["roster.json"] = encoded([{k:v for k, v in row.items() if k != "source"}
                                             for row in roster])
        keep = {"136-audit": ("records",), "126-B2": ("primary", "control", "supported"),
                "139": ("unchanged",), "142": ("train",)}
        if key in keep:
            name = "freeze.json" if key == "142" else "results.json"
            src = json.loads(z.read(name))
            files[name] = encoded({k:src[k] for k in keep[key]})
        files["SHA256SUMS"] = checksums(files)
        return files


def build(source, target):
    here = Path(__file__).resolve().parent
    files = {"verify.py":(here/"verify_replay.py").read_text(encoding="utf-8").encode("utf-8"),
             "README.md":(here/"REPLAY.md.in").read_text(encoding="utf-8").encode("utf-8")}
    for k in sorted(SOURCES):
        for name, data in panel(source, k).items():
            if ("\\" in name or ".." in PurePosixPath(name).parts or
                    not re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", name)):
                raise ValueError(name)
            files[f"{k}/{name}"] = data
    render = runpy.run_path(str(here/"verify_replay.py"))["contrast_table"]
    files["contrasts.csv"] = render(lambda k, name:json.loads(files[k+"/"+name]))
    files["SHA256SUMS"] = checksums(files)
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        for name in sorted(files):
            item = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            z.writestr(item, files[name], compress_type=ZIP_DEFLATED, compresslevel=6)
    with target.open("xb") as f:
        f.write(buf.getvalue())
    print(target.name, len(files), sha256(buf.getvalue()).hexdigest())


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
