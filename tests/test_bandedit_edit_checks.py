"""Offline supplement checks using synthetic records only."""

from hashlib import sha256
from zipfile import ZipFile

import pytest

from phc2d.workflows.inverse.bandedit import build_edit_checks, verify_edit_checks


@pytest.mark.parametrize("problem", ["extra", "missing", "changed", "duplicate"])
def test_manifest_is_exact(tmp_path, monkeypatch, problem):
    check = verify_edit_checks.manifest
    monkeypatch.setattr(verify_edit_checks, "ROOT", tmp_path)
    data = tmp_path / "table.csv"
    data.write_bytes(b"demo")
    entry = sha256(data.read_bytes()).hexdigest() + "  table.csv\n"
    manifest = tmp_path / "SHA256SUMS"
    manifest.write_text(entry, encoding="ascii")
    check()
    if problem == "extra":
        (tmp_path / "more.csv").touch()
    elif problem == "missing":
        data.unlink()
    elif problem == "changed":
        data.write_bytes(b"other")
    else:
        manifest.write_text(entry * 2, encoding="ascii")
    with pytest.raises(ValueError):
        check()


def test_decline_different_companions_and_unverified_sources(tmp_path):
    path = tmp_path / "EXP-INV-146-paired.csv"
    path.write_bytes(b"other")
    with pytest.raises(ValueError, match="source digest"):
        build_edit_checks.build(tmp_path, tmp_path / "out.zip")
    assert not (tmp_path / "out.zip").exists()
    for key in ("CORE", "COHORTS"):
        with pytest.raises(ValueError, match="original companion"):
            verify_edit_checks.checked_archive(path, getattr(verify_edit_checks, key))


def test_deterministic_archive_and_no_overwrite(tmp_path, monkeypatch):
    build = build_edit_checks.build
    source = tmp_path / "EXP-INV-143.zip"
    paired = tmp_path / "EXP-INV-146-paired.csv"
    paired.write_bytes(b"table")
    with ZipFile(source, "w") as z:
        z.writestr("example.csv", b"data")
    monkeypatch.setattr(
        build_edit_checks, "SOURCES", {"143": sha256(source.read_bytes()).hexdigest()}
    )
    monkeypatch.setattr(build_edit_checks, "PAIRED", sha256(paired.read_bytes()).hexdigest())
    first, second = tmp_path / "a.zip", tmp_path / "b.zip"
    build(tmp_path, first)
    build(tmp_path, second)
    assert first.read_bytes() == second.read_bytes()
    with pytest.raises(FileExistsError):
        build(tmp_path, first)
    with ZipFile(source, "w") as z:
        z.writestr("../example.csv", b"data")
    monkeypatch.setattr(
        build_edit_checks, "SOURCES", {"143": sha256(source.read_bytes()).hexdigest()}
    )
    with pytest.raises(ValueError, match="archive path"):
        build(tmp_path, tmp_path / "bad.zip")
    assert not (tmp_path / "bad.zip").exists()
