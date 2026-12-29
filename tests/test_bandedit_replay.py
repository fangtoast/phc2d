"""Check the standalone release guards without requiring research data."""

import numpy as np
import pytest

from phc2d.workflows.inverse.bandedit import build_cohorts, build_replay, verify_replay


@pytest.mark.parametrize("change", ["extra", "missing", "modified", "duplicate"])
def test_replay_manifest(tmp_path, monkeypatch, change):
    monkeypatch.setattr(verify_replay, "ROOT", tmp_path)
    data = tmp_path/"102"/"x.npy"
    data.parent.mkdir()
    data.write_bytes(b"example")
    manifest = tmp_path/"SHA256SUMS"
    original = build_replay.checksums({"102/x.npy": data.read_bytes()})
    manifest.write_bytes(original)
    verify_replay.verify_manifest()
    if change == "extra":
        (tmp_path/"unlisted.py").touch()
    elif change == "missing":
        data.unlink()
    elif change == "modified":
        data.write_bytes(b"other")
    else:
        manifest.write_bytes(original*2)
    with pytest.raises(ValueError):
        verify_replay.verify_manifest()


def test_mismatched_inputs_rejected_before_extraction(tmp_path):
    archive = tmp_path/"EXP-INV-102.zip"
    archive.write_bytes(b"not the authorized archive")
    with pytest.raises(ValueError, match="Archive changed"):
        build_replay.panel(tmp_path, "102")
    with pytest.raises(ValueError, match="Unexpected input digest"):
        build_cohorts.build(archive, archive, tmp_path, tmp_path/"output.zip")
    assert not (tmp_path/"output.zip").exists()


def test_cross_panel_order_matters():
    rows = {"noise": np.array([3, 5]), "status": np.array(["miss", "hit"])}
    verify_replay.same(rows, dict(rows), "noise status")
    with pytest.raises(AssertionError):
        verify_replay.same(rows, dict(rows, noise=rows["noise"][::-1]), "noise status")


def test_standalone_archive_resources():
    """The core and B8 ZIPs are inputs to later checks with fixed digests."""
    from hashlib import sha256
    from importlib.resources import files

    package = files("phc2d.workflows.inverse.bandedit")
    expected = {
        "REPLAY.md.in": "cadf6bbfb56c7b7435a5527b05d893e3c76b22e3b262c357bb982a19367f836f",
        "COHORTS.md.in": "c9221798c3938ec4f7e5a68db0a6657e8707a0d38d822de5a952b948cf09d651",
        "verify_cohorts.py.in": "100d192e5453e70ce618809f4af61dc0e7b7ee9d2f86f8ffcc12db6b68bf237f",
    }
    for name, digest in expected.items():
        data = package.joinpath(name).read_bytes().replace(b"\r\n", b"\n")
        assert sha256(data).hexdigest() == digest
    for name in ("DENSE_PANEL.md.in", "EDIT_CHECKS.md.in", "TIMING.md.in"):
        assert package.joinpath(name).read_text(encoding="utf-8").startswith("# ")
