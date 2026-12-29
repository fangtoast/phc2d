---
title: EXP-INV-824 跨求解器的达标分歧
summary: 有限元新增的七例中，MPB 保留 252 号调准和 125 号覆盖，其他五个推荐未达标。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-824
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨求解器的达标分歧
dataset_scope: 815 与 810 同一起点同一动作，逐任务比较有限元和 MPB。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-824_202612211411
---

# 跨求解器的达标分歧

165、179 在 MPB 中未开隙，359 未调准，104、330 未覆盖。252 的扩容推荐调准，但七选一两种方案未决。125 的方向推荐内缩后仍覆盖 0.49，原样及其余三法均未覆盖。不能用这七例推断全部七个候选的 MPB 上限。

四十九选一方向法在 358 个共同可判的覆盖起点中，有限元命中 133 个，MPB 标称命中 127 个，七例仅有限元命中，一例仅 MPB 命中。去掉 125 所在噪声组，方向减总量的内缩平均覆盖得分差由 0.02118 个百分点降至约 0.000042 个百分点。带边误差见 825，临界方案见 832。

[逐例](../../../runs/20261221/EXP-INV-824_202612211411/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-824_202612211411/verified.sha256)

[方案](../../../experiments/research/EXP-INV-824-跨求解器的达标分歧.md) · [统计](../../../runs/20261221/EXP-INV-824_202612211411/metrics.json)
