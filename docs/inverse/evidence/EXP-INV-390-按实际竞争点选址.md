---
title: EXP-INV-390 按实际竞争点选址
summary: 以 Γ 替换 Q 参与等面积选址，新边界 48 对的五点兼容分数从 0.000329 提高到 0.000487。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-390
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 按实际竞争点选址
dataset_scope: 请求 8，九组等面积干预，MPB 分辨率 128 的五点结果
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-390_202612200829
---

# 按实际竞争点选址

沿用 [383](EXP-INV-383-竞争临界点全区复核.md) 的解释，按 M 高出五点最低频率的差与目标裕量的较小值统一评价。改变联合选址依据，仍用同一组波矢实算。表中单位为归一化频率的百万分之一。

| 区域与增减对数 | 只压低 X | 按 Q 选址 | 按 Γ 选址 | Γ 方案的 M 落后量 | Γ 方案裕量 |
|---|---:|---:|---:|---:|---:|
| 原差异区 32 | 0 | 533 | 416 | 416 | 649 |
| 新边界 32 | 0 | 157 | 194 | 194 | 286 |
| 新边界 48 | 0 | 329 | 487 | 556 | 487 |
| 新边界 64 | 0 | 248 | 307 | 523 | 307 |

九组中两种联合选址都只在表内四组实现两项同时为正，另五组均未实现。只压低 X 的九组均未实现。新边界 48 对通过主例判据。原差异区 32 对的裕量虽增加，M 落后量减小成为限制，综合分数反而降低。现有结果来自同一请求，且 Γ 来自已知结果。[392](../../../experiments/research/EXP-INV-392-实际竞争点选址全区复核.md) 复核四组全区表现。

[逐例](../../../runs/20261220/EXP-INV-390_202612200829/details.csv) · [核验](../../../runs/20261220/EXP-INV-390_202612200829/verified.sha256)

[方案](../../../experiments/research/EXP-INV-390-按实际竞争点选址.md) · [统计](../../../runs/20261220/EXP-INV-390_202612200829/metrics.json)
