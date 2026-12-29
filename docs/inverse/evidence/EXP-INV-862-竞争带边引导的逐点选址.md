---
title: EXP-INV-862 竞争带边引导的逐点选址
summary: 逐点跟踪竞争带边，在三项有限元任务中均优于总场选址和旧方法。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-862
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 竞争带边引导的逐点选址
dataset_scope: 61 组 366 个 B3–B4 起点，2533 个修改掩膜
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-862_202612212318
---

# 竞争带边引导的逐点选址

每次选择下一个边界点时，按当前累积变化重估五个峰和五个谷，让决定带隙的位置可以变化。两个方向各最多修改 24 点。

| 达标数 | 总场 | 逐点竞争 | 851 旧方法 |
|---|---:|---:|---:|
| 开隙 | 231 | 247 | 229 |
| 调准 | 69 | 76 | 70 |
| 覆盖 | 142 | 156 | 127 |

三个任务分别设计，不能把各项成功数相加。六项评分比较均通过校正。开隙任务逐点法平均改 22.83 点，总场法只改 7.93 点，需用 863 排除修改量的影响。M9 分配 554.65 核时。

[逐例](../../../runs/20261221/EXP-INV-862_202612212318/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-862_202612212318/verified.sha256)

[方案](../../../experiments/research/EXP-INV-862-竞争带边引导的逐点选址.md) · [统计](../../../runs/20261221/EXP-INV-862_202612212318/metrics.json)
