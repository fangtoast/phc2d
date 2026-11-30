"""Deterministic target identities and per-stage random seeds.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import hashlib
from typing import Any

import numpy as np

from phc2d.inverse.config import GenerativeInverseConfig
from phc2d.inverse.runtime_support import _to_jsonable


def stable_seed(base_seed: int, *parts: Any) -> int:
    payload = "|".join(str(item) for item in (base_seed, *parts))
    digest = hashlib.blake2b(payload.encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(digest[:4], "little", signed=False)


def condition_seed(cfg: GenerativeInverseConfig, target_id: str, index: int) -> int:
    return stable_seed(cfg.seed + cfg.candidate_seed_offset, "generator", target_id, index)


def surrogate_seed(cfg: GenerativeInverseConfig, target_id: str, index: int) -> int:
    return stable_seed(cfg.seed + cfg.surrogate_seed_offset, "surrogate", target_id, index)


def replay_seed(cfg: GenerativeInverseConfig, target_id: str, index: int) -> int:
    return stable_seed(cfg.seed + cfg.replay_seed_offset, "replay", target_id, index)


def target_to_condition_dict(cfg: GenerativeInverseConfig, target_id: str, target: np.ndarray) -> dict[str, Any]:
    return {cfg.condition_target: _to_jsonable(target), "target_id": target_id}


def target_id(cfg: GenerativeInverseConfig, target_index: int, local_pos: int) -> str:
    return f"{cfg.experiment_id}_seed{int(cfg.seed)}_{cfg.condition_target}_{int(target_index):05d}_{local_pos:03d}"
