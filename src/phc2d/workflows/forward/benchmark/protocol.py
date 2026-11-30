"""Parse benchmark configurations and identify model, data and split contracts.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.forward.config import ForwardRunConfig
from phc2d.models import describe_model_identity


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str)


def sha256(payload: str | bytes) -> str:
    if isinstance(payload, str):
        data = payload.encode("utf-8")
    else:
        data = payload
    return hashlib.sha256(data).hexdigest()


def hash_array(values: Any) -> str:
    arr = np.asarray(values, dtype=np.int64).ravel()
    return sha256(arr.astype(np.int64).tobytes())


def dataset_hash(path: Path) -> str:
    return sha256(path.read_bytes())


def split_signature(bundle: Any) -> dict[str, str]:
    return {
        "idx_train_hash": hash_array(bundle.idx_train),
        "idx_val_hash": hash_array(bundle.idx_val),
        "idx_test_hash": hash_array(bundle.idx_test),
    }


def sample_id_signature(bundle: Any) -> dict[str, str]:
    train_ids = [str(bundle.metadata[int(idx)]["sample_id"]) for idx in bundle.idx_train if int(idx) < len(bundle.metadata)]
    val_ids = [str(bundle.metadata[int(idx)]["sample_id"]) for idx in bundle.idx_val if int(idx) < len(bundle.metadata)]
    test_ids = [str(bundle.metadata[int(idx)]["sample_id"]) for idx in bundle.idx_test if int(idx) < len(bundle.metadata)]
    return {
        "train_sample_ids_hash": sha256(canonical_json(train_ids)),
        "val_sample_ids_hash": sha256(canonical_json(val_ids)),
        "test_sample_ids_hash": sha256(canonical_json(test_ids)),
        "train_sample_id_count": len(train_ids),
        "val_sample_id_count": len(val_ids),
        "test_sample_id_count": len(test_ids),
    }


def case_config_hash(config: ForwardRunConfig) -> str:
    payload = config.to_resolved_dict()
    output = payload.get("output")
    if isinstance(output, dict):
        output = dict(output)
        output.pop("run_dir", None)
        output.pop("report", None)
        payload["output"] = output
    return sha256(canonical_json(payload))


def identity_payload(
    request_model: str,
    model: Any,
    *,
    model_params: Mapping[str, Any],
    config_hash: str,
    split_hash: str,
    dataset_hash: str,
) -> dict[str, Any]:
    payload = describe_model_identity(
        model,
        request_model,
        model_kwargs=model_params,
    )
    payload.update(
        {
            "config_hash": config_hash,
            "split_hash": split_hash,
            "dataset_hash": dataset_hash,
            "model_source_file": payload["source_file"],
            "state_dict_key_hash": payload["state_dict_schema_hash"],
        }
    )
    return payload


def as_mapping(value: Any, *, name: str) -> dict[str, Any]:
    if value is None:
        return {}
    if isinstance(value, Mapping):
        return dict(value)
    raise TypeError(f"{name} must be a mapping")


def parse_benchmark_cases(config: ForwardRunConfig, raw: Mapping[str, Any]) -> list[dict[str, Any]]:
    model_cfg = as_mapping(raw.get("model"), name="model")
    dataset_cfg = as_mapping(raw.get("dataset"), name="dataset")
    model_default = config.model_name
    model_candidates = as_sequence(model_cfg.get("candidates"), name="model.candidates", cast_str=True)
    case_matrix = as_sequence(raw.get("benchmark"), name="benchmark") or as_sequence(raw.get("cases"), name="cases")
    if case_matrix is None:
        input_repr_list = as_sequence(
            dataset_cfg.get("input_representations"),
            name="dataset.input_representations",
            cast_str=True,
            include_single=True,
            fallback=[str(config.representation.input_repr)],
        )
        if not model_candidates:
            model_candidates = [model_default]
        cases: list[dict[str, Any]] = []
        for input_repr in input_repr_list:
            for model_name in model_candidates:
                cases.append(
                    {
                        "input_repr": input_repr,
                        "model": model_name,
                        "output_target": str(config.representation.output_target),
                        "model_params": dict(config.model_params),
                    }
                )
        return cases
    case_values: list[dict[str, Any]] = []
    for item in case_matrix:
        case = as_mapping(item, name="benchmark item")
        case_values.append(
            {
                "input_repr": str(case.get("input_repr", config.representation.input_repr)),
                "model": str(case.get("model", model_default)),
                "output_target": str(case.get("output_target", config.representation.output_target)),
                "model_params": dict(config.model_params, **dict(case.get("model_params", {}))),
            }
        )
    return case_values


def as_sequence(
    value: Any,
    name: str,
    *,
    cast_str: bool = False,
    include_single: bool = False,
    fallback: list[str] | None = None,
) -> list[Any] | None:
    if value is None:
        if fallback is not None:
            return fallback
        return None
    if not isinstance(value, list):
        if include_single:
            return [str(value)]
        raise TypeError(f"{name} must be a list")
    values = []
    for item in value:
        if cast_str:
            if isinstance(item, str):
                values.append(item)
            else:
                values.append(str(item))
        else:
            values.append(item)
    return values
