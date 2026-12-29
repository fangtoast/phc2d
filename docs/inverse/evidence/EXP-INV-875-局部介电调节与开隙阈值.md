---
title: EXP-INV-875 局部介电调节与开隙阈值
summary: 144 号逐点位置在局部介电常数 4.5 时闭隙、4.0 时开隙，同幅总场位置全程闭隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-875
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 局部介电调节与开隙阈值
dataset_scope: 同一起点的两套 24 点位置，16 档介电常数，192 与 256 有限元网格。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-875_202612220757
---

# 局部介电调节与开隙阈值

256 网格上，逐点位置从 4.5 调至 4.0，第三带峰上升约 0.000054，第四带谷上升约 0.000509，有符号带宽由 −0.000120 增至 0.000336。192 网格也从负转正。同幅总场位置降至 1 时仍为 −0.000362。这里能辨认开隙发生的相邻档位，尚不能确定精确阈值。开出的带隙未覆盖 0.44。中间介电常数为数值干预，结论仅限本例。

[逐例](../../../runs/20261222/EXP-INV-875_202612220757/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-875_202612220757/verified.sha256)

[方案](../../../experiments/research/EXP-INV-875-局部介电调节与开隙阈值.md) · [统计](../../../runs/20261222/EXP-INV-875_202612220757/metrics.json)
