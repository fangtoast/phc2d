---
title: EXP-INV-815 方向与候选规模交叉复核
summary: 四十九选一时方向法的带宽和调频改善通过两种口径，覆盖得分的内缩区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-815
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 方向与候选规模交叉复核
dataset_scope: 360 个起点，60 个噪声组，1677 个去重结构的全区 MPB 数值复核。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-815_202612211309
---

# 方向与候选规模交叉复核

每项任务取五种方案均通过数值判定的起点。按原样、七选一总量、七选一方向、四十九选一总量、四十九选一方向排列。

| 任务 | 共同起点 | 标称达标数 | 内缩达标数 |
|---|---:|---|---|
| 开隙 | 358 | 238、245、245、244、245 | 238、244、244、244、245 |
| 调准 | 357 | 11、25、26、28、30 | 11、25、26、28、30 |
| 覆盖 | 358 | 114、124、124、126、127 | 112、122、122、125、126 |

同为四十九选一时，方向法内缩后的平均相对带宽提升 0.00922 个百分点，调频共同开隙样本的中心绝对误差减少 0.00008194。覆盖得分增加 0.02118 个百分点，区间为 [−0.00289, 0.10608] 个百分点。方向法自身扩容的三项得分比较均通过，扩容与方向的交互只有调频通过。判据针对平均得分和达标数不降，不能推断达标率显著上升。

32 片共 1316.37 核时。逐结构核对 15115 个阶段、3580115 个波矢点。只验证入选方案，见 824 的逐例分歧。

[逐例](../../../runs/20261221/EXP-INV-815_202612211309/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-815_202612211309/verified.sha256)

[方案](../../../experiments/research/EXP-INV-815-方向与候选规模交叉复核.md) · [统计](../../../runs/20261221/EXP-INV-815_202612211309/metrics.json)
