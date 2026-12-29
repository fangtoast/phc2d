"""Time and score bare Bloch solvers on the full K5 validation split."""

import json
import sys
import time

import numpy as np

from phc2d.physics.anisotropic_bloch_pwe import AnisotropicBlochOperator
from .k5_validation import gaps, load_validation, start_run


def score(w, t):
    if not np.isfinite(w).all() or w.shape != t.shape:
        raise ValueError("Invalid prediction")
    p, y = gaps(w) > 0, gaps(t) > 0
    lo = abs(w.max(1) - t.max(1)).mean(0)[:-1]
    hi = abs(w.min(1) - t.min(1)).mean(0)[1:]
    return dict(
        mre_pct=float(100 * np.mean(abs((w[:, :, 1:] - t[:, :, 1:]) / t[:, :, 1:]))),
        fn=(y & ~p).sum(0).tolist(),
        fp=(p & ~y).sum(0).tolist(),
        lower_mae=lo.tolist(),
        upper_mae=hi.tolist(),
        high_mae=float(np.mean((lo[6:] + hi[6:]) / 2)) if len(lo) > 6 else None,
    )


def benchmark(op, x, backend):
    import torch

    times = []
    for _ in range(4):
        u = x.detach().requires_grad_()
        torch.cuda.synchronize()
        begin = time.perf_counter()
        w = op.dispersion_torch(u, backend=backend)
        torch.cuda.synchronize()
        mid = time.perf_counter()
        w[:, :, 1:].square().mean().backward()
        torch.cuda.synchronize()
        times.append([mid - begin, time.perf_counter() - begin])
        if not torch.isfinite(u.grad).all():
            raise ValueError("Nonfinite backward")
    f, step = np.median(times[1:], axis=0)
    return dict(forward_ms=1000 * f, step_ms=1000 * step), w.detach().cpu().numpy()


def main(path):
    import torch
    import h5py

    cfg, idx, t, k = load_validation(path)
    cfg.update(device=torch.cuda.get_device_name(), torch=str(torch.__version__), dtype="float32")
    torch.set_num_threads(cfg["threads"])
    root = start_run(cfg)
    with h5py.File(cfg["dataset"]["path"]) as f:
        x = torch.tensor(f[cfg["dataset"]["grid_field"]][idx], device="cuda", dtype=torch.float32)
    rows = []
    start = time.perf_counter()
    batch = cfg["batch"]
    for cutoff in cfg["cutoffs"]:
        for ani in (True, False):
            op = AnisotropicBlochOperator(
                tuple(x.shape[-2:]),
                max_g2=cutoff,
                num_bands=t.shape[-1],
                anisotropic=ani,
                k_grid_side=int(np.sqrt(len(k))),
            )
            dist = np.abs(k[:, None, :] - op.k_tr_np).max(-1)
            dist = np.minimum(dist, np.abs(k[:, None, :] + op.k_tr_np).max(-1))
            if dist.min(1).max() > 1e-7:
                raise ValueError("Mismatch in k grid")
            timing = {}
            for backend in ("cpu", "native", "chunked"):
                stats, values = benchmark(op, x[:batch], backend)
                if not timing:
                    reference = values
                stats["delta_ex_gamma_band1"] = float(
                    abs(values[:, :, 1:] - reference[:, :, 1:]).max()
                )
                timing[backend] = stats
                print(cutoff, ani, backend, stats, flush=True)
            best = min(timing, key=lambda key: timing[key]["step_ms"])
            w = np.concatenate(
                [op.dispersion_torch(block, backend=best).cpu().numpy() for block in x.split(batch)]
            )[:, dist.argmin(1)]
            np.savez(root / f"g{cutoff}_ani{int(ani)}.npz", idx=idx, w=w, k=k)
            row = dict(
                g2=cutoff,
                M=op.basis_size,
                anisotropic=ani,
                backend=best,
                timing=timing,
                epoch_s=timing[best]["step_ms"] * np.ceil(cfg["train_size"] / batch) / 1000,
                elapsed=time.perf_counter() - start,
                cpu=time.process_time(),
                **score(w, t),
            )
            rows.append(row)
            (root / "results.json").write_text(json.dumps(rows, indent=2))
            with (root / "run.log").open("a") as log:
                print(json.dumps(row), file=log)
            (root / "metrics.json").write_text(
                json.dumps(
                    dict(
                        completed=len(rows),
                        expected=2 * len(cfg["cutoffs"]),
                        eligible=[
                            r["M"]
                            for r in rows
                            if r["anisotropic"] and r["epoch_s"] <= cfg["epoch_limit"]
                        ],
                    )
                )
            )


if __name__ == "__main__":
    main(sys.argv[1])
