"""Build a deterministic offline companion from the seven original archives and paired CSV."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


SOURCES = {
    "143": "8784bf289a297eda15f9c7f5e7a26c9405dd02ca9689f6e5a0b6f9f5f6046bd6",
    "144": "ecab7085150101340de02ccdd1efe81dae0c61abb0f3b82fbdb8bcf338d14418",
    "145": "ebb654514164a4ccfa2a6e716df6991fa8fe11d55dfd0f5d52000030a0f84d59",
    "146": "b374699e344c4140437686d9cb6958dea1db2abcfb827d6db766c1ddbcf6d364",
    "147": "a69d2179643c6d1fd4c9116cb787369f31be2a589da20836630f615834738dbf",
    "149": "9f230a2043faaa4ca31c485c42d0941407847627c5a2bb8d25dda3c43844ad71",
    "151": "038cfe1340e4eef9027bc235d9e818448522ce3975bf227ebf9572e4e3734e36",
}
PAIRED = "bbcb657c96f4b567c800e4ca951b88490ccf0922477c24fec6d17b8be3314cb1"


def checked(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected source digest for {path.name}")
    return data


def build(source, dest):
    here = Path(__file__).resolve().parent
    files = {"paired.csv": checked(source / "EXP-INV-146-paired.csv", PAIRED)}
    for key, h in SOURCES.items():
        data = checked(source / f"EXP-INV-{key}.zip", h)
        with ZipFile(BytesIO(data)) as z:
            if z.testzip() or len(set(z.namelist())) != len(z.namelist()):
                raise ValueError("Corrupt or duplicate member")
            for name in z.namelist():
                path = PurePosixPath(name)
                if (
                    not name.isascii()
                    or "\\" in name
                    or ":" in name
                    or path.is_absolute()
                    or ".." in path.parts
                    or path.as_posix() != name
                ):
                    raise ValueError("Unexpected archive path")
                files[key + "/" + name] = z.read(name)
    for original, packed in (
        ("verify_edit_checks.py", "verify.py"),
        ("EDIT_CHECKS.md.in", "README.md"),
    ):
        files[packed] = (here / original).read_bytes().replace(b"\r\n", b"\n")
    files["SHA256SUMS"] = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    ).encode("ascii")
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, data in sorted(files.items()):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)
    with dest.open("xb") as stream:
        stream.write(buffer.getvalue())
    print("Built", len(files), "files", sha256(buffer.getvalue()).hexdigest())


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
