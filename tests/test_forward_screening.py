"""End-to-end frozen screening with synthetic spectra. No training or solver."""

import hashlib
import json

import numpy as np
import pytest
import yaml

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.runs.core import write_json
from phc2d.workflows.forward.band_diagnostics import screening

h5py = pytest.importorskip("h5py")


def _read(path):
    return json.loads(path.read_bytes())


@pytest.fixture
def sample(tmp_path, monkeypatch):
    root = tmp_path
    n = 8
    k_points = np.array([[0, 0], [0, 0.5]], dtype=np.float32)
    k_sha = hashlib.sha256(k_points.tobytes()).hexdigest()
    masks = np.broadcast_to(np.arange(n)[:, None, None] / n, (n, 2, 2))
    ids = [f"c{i}" for i in range(n)]
    spectra = np.tile([[0.1, 0.2], [0.25, 0.4]], (n, 1, 1))
    spectra[2::4, 0, 1] = 0.253
    source = root / "pilot"
    source.mkdir()
    summary = write_json(source / "results.json", dict(
        usage="validation_only", pilot_eligible=[], test_executed=False,
        completed_seeds=["0"], completed_arms=4,
    ))
    snapshot = source / "config.resolved.yaml"
    snapshot.write_text(yaml.safe_dump(dict(dataset=dict(grid_field="mask"),
                                           k_points_sha256=k_sha, evaluation=dict(target_pair=1))))
    checkpoints = {}
    for arm in "ABCD":
        path = source / "seed_0" / arm / "model.pt"
        path.parent.mkdir(parents=True)
        path.write_bytes(arm.encode())
        checkpoints[arm] = file_sha256(path)

    class Frozen:
        selection_split = "validation"
        k_points_sha256 = k_sha

        def __init__(self, checkpoint, *, sha256, device):
            assert sha256 == file_sha256(checkpoint) and device == "cpu"
            self.arm = checkpoint.parent.name

        def predict(self, m):
            pred = spectra[(m[:, 0, 0] * n).astype(int)].copy()
            if self.arm == "D":
                pred[:, 0, 1] += 0.06
            return pred

    monkeypatch.setattr(screening, "FrozenBandAdapter", Frozen)
    dataset = root / "synthetic.h5"
    with h5py.File(dataset, "w") as h:
        h["sample_id"] = np.array(ids, dtype="S")
        h["Wh"], h["mask"], h["k_points"] = spectra, masks, k_points
        h["idx_val"], h["idx_train"], h["idx_test"] = np.arange(n), [], []
    split = dict(val=n, train=0, test=0)
    cfg = dict(
        dataset=dict(output_path=str(dataset), sample_count=n, split=split),
        generator=dict(material_fraction_strata=2), solver=dict(num_bands=2, use_proxy=False),
        calibration=dict(per_stratum_per_group=2, grid_field="mask"),
        screening=dict(source_suite=str(source), checkpoint_sha256=checkpoints,
                       source_config_sha256=file_sha256(snapshot), source_results_sha256=file_sha256(summary),
                       reference="A", seed=0, batch_size=3, bootstrap_replicates=100, narrow_max=0.005),
    )
    config = root / "config.yaml"
    config.write_text(yaml.safe_dump(cfg))
    (root / "config.resolved.yaml").write_text(yaml.safe_dump(dict(cfg, run_options={})))
    plan = root / "sample_plan.jsonl"
    plan.write_text("".join(json.dumps(dict(sample_index=i, sample_id=name, split="val", stratum=i%2))
                            + "\n" for i, name in enumerate(ids)))
    identity = dict(config_sha256=file_sha256(config), plan_sha256=file_sha256(plan))
    write_json(root / "resource.json", identity)
    roster = write_json(root / "calibration_roster.json", dict(
        **identity, status="passed", deduplication=dict(collisions=0),
        calibration_indices=list(range(4)), evaluation_indices=list(range(4, n)),
        area_hashes=[hash_raster_content(m, material_kind="area_fraction") for m in masks],
    ))
    write_json(root / "roster_lock.json", dict(**identity, roster_sha256=file_sha256(roster)))
    boundary = "wsl_meep_env_real_mpb"
    write_json(root / "run.meta.json", dict(validation_boundary=boundary))
    write_json(root / "metrics.json", dict(real_mpb_generation_completed=True, solver_failure_rate=0))
    write_json(root / "solver_provenance.json", dict(
        real_mpb_generation_eligible=True, execution_boundary=boundary, backend="meep.mpb.ModeSolver",
        solver=cfg["solver"], dataset_file_hash=file_sha256(dataset),
    ))
    (root / "dataset_manifest.yaml").write_text(yaml.safe_dump(dict(
        sample_count=n, split=split, dataset_sha256=file_sha256(dataset))))
    return config, root


def test_thresholds_written_before_evaluation_and_recovery(sample, monkeypatch):
    config, root = sample
    read = h5py.Dataset.__getitem__
    roles = []

    def track(dataset, key, *args, **kwargs):
        if dataset.name == "/Wh":
            roles.append(list(key))
            if max(key) >= 4:
                assert (root / "screening/thresholds.json").is_file()
        return read(dataset, key, *args, **kwargs)

    monkeypatch.setattr(h5py.Dataset, "__getitem__", track)
    out = screening.run(config, root)
    assert roles == [[0, 1, 2, 3], [4, 5, 6, 7]]
    stats = _read(out / "metrics.json")
    assert stats["strict_zero"]["arms"]["D"]["micro"]["fp"] == 3
    assert stats["screening"]["arms"]["D"]["micro"]["fp"] == 0
    assert stats["physical"]["D"]["micro"]["fp"] == 3
    assert stats["screening"]["paired_counts"]["D-A"]["narrow_fn"]["delta"] == 0
    monkeypatch.setattr(screening, "FrozenBandAdapter", None)
    assert screening.run(config, root) == out
    (out / "D.npy").write_bytes(b"changed")
    with pytest.raises(ValueError, match="stale prediction"):
        screening.run(config, root)


@pytest.mark.parametrize("failure", ["overlap", "strata", "lock", "dataset", "solver", "threshold"])
def test_reject_invalid_evidence(sample, failure):
    cfg, root = sample
    path, lock = root / "calibration_roster.json", root / "roster_lock.json"
    if failure == "solver":
        write_json(root / "metrics.json", dict(real_mpb_generation_completed=False))
    elif failure == "dataset":
        with h5py.File(root / "synthetic.h5", "r+") as h:
            h["Wh"][0, 0, 0] = 0.8
    elif failure == "threshold":
        write_json(root / "screening/thresholds.json", {"thresholds": {}})
    else:
        row = _read(path)
        if failure == "strata":
            row.update(calibration_indices=[0, 2, 4, 6], evaluation_indices=[1, 3, 5, 7])
        else:
            row["evaluation_indices"][0] = 1
        write_json(path, row)
        if failure != "lock":
            write_json(lock, dict(_read(lock), roster_sha256=file_sha256(path)))
    with pytest.raises(ValueError):
        screening.run(cfg, root)
    assert not (root / "screening/results.json").exists()
