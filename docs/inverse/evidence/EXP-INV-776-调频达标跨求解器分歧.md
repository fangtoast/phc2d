---
title: EXP-INV-776 调频达标跨求解器分歧
summary: 几何校准的 70 个有限元调频达标中 3 个未纳入共同有效集合，8 个未在 MPB 达标，另新增 3 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-776
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 调频达标跨求解器分歧
dataset_scope: 384 个 B3–B4 TE 已见起点的同掩膜配对，MPB 六臂共同有效 372 个。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-776_202612211031
---

# 调频达标跨求解器分歧

共同有效集合内，几何校准的 67 个有限元达标中有 59 个获 MPB 128 确认，加上 3 个新增为 62 个。多峰谷原场能从 46 个保留 39 个，新增 10 个至 49 个。

几何校准的 11 个分歧中，MPB 中心均低于有限元。固定 MPB 128 给出的带边位置后用 192 复算，原 8 个失去的达标恢复 1 个，新增 3 个中保留 2 个。777 将对全部共同有效结构检验中心偏差。

[逐例](../../../runs/20261221/EXP-INV-776_202612211031/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-776_202612211031/verified.sha256)

[方案](../../../experiments/research/EXP-INV-776-调频达标跨求解器分歧.md) · [统计](../../../runs/20261221/EXP-INV-776_202612211031/metrics.json)
