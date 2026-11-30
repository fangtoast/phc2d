"""Adapt dataset rows and split identities for native forward prediction.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from phc2d.data import (
    DataRepresentationSpec,
    infer_dataset_schema,
    load_forward_dataset,
    make_input,
    make_target,
    validate_representation_compatibility,
)
from phc2d.forward.config import ForwardRunConfig


def sample_rows(bundle: Any, spec: DataRepresentationSpec) -> tuple[np.ndarray, np.ndarray]:
    inputs: list[np.ndarray] = []
    targets: list[np.ndarray] = []
    for idx in range(bundle.n_samples):
        row = {
            "rho": bundle.rho[idx],
            "Wh": bundle.Wh[idx],
            "metadata": bundle.metadata[idx] if idx < len(bundle.metadata) else {},
        }
        inputs.append(np.asarray(make_input(row, spec), dtype=np.float32))
        targets.append(np.asarray(make_target(row, spec), dtype=np.float32))
    x = np.stack(inputs, axis=0).astype(np.float32)
    y = np.stack(targets, axis=0).astype(np.float32)
    if x.ndim == 4 and x.shape[-1] in {1, 2, 3, 4}:
        x = np.transpose(x, (0, 3, 1, 2))
    return x, y


def split_indices(bundle: Any, split: str) -> np.ndarray:
    key = str(split).lower()
    if key in {"train", "idx_train"}:
        idx = bundle.idx_train
    elif key in {"val", "valid", "validation", "idx_val"}:
        idx = bundle.idx_val
    elif key in {"test", "idx_test"}:
        idx = bundle.idx_test
    else:
        raise ValueError(f"Unknown split: {split}")
    if len(idx) == 0:
        fallback = bundle.idx_val if len(bundle.idx_val) else bundle.idx_train
        return np.asarray(fallback, dtype=np.int64)
    return np.asarray(idx, dtype=np.int64)


def load_arrays(config: ForwardRunConfig) -> tuple[Any, np.ndarray, np.ndarray]:
    schema = infer_dataset_schema(config.dataset_path)
    problems = validate_representation_compatibility(schema, config.representation)
    if problems:
        joined = "; ".join(problems)
        raise ValueError(f"Config is incompatible with dataset schema: {joined}")
    suffix = config.dataset_path.suffix.lower()
    if suffix in {".h5", ".hdf5"}:
        if is_schema_smoke(config):
            raise RuntimeError(
                "Schema-only mode for HDF5 near-field data is handled by _run_forward_schema_smoke."
            )
        raise ValueError("Near-field HDF5 data requires schema-only execution mode in this repository stage.")
    bundle = load_forward_dataset(config.dataset_path)
    x, y = sample_rows(bundle, config.representation)
    return bundle, x, y


NEAR_FIELD_OUTPUTS = {"near_field_te", "near_field_tm", "near_field_te_tm"}


def is_schema_smoke(config: ForwardRunConfig) -> bool:
    execution = str(config.execution).strip().lower()
    return (not config.training_enabled) or execution in {"schema_only", "schema-smoke"}
