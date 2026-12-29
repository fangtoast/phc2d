---
title: EXP-INV-775 共享比例新起点调频
summary: 六项比较仅晶胞内平均相对于按方向和带号校准通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-775
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 共享比例新起点调频
dataset_scope: 336 个新噪声起点，复用 747、750、772，补算 267 个掩膜。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-775_202612211025
---

# 共享比例新起点调频

原场能、单比例、分方向、分方向与带号、晶胞内平均、逐位置校准分别达标 51、63、59、60、61、64 个，开隙 234、231、229、232、232、232 个。晶胞内平均相对按方向和带号的校准，在 230 个共同开隙起点上平均减少中心绝对误差 0.00006613，区间为 0.00000604 至 0.00013102。

单比例较原场能减少中心误差 0.00012666，但开隙少 3 个。逐位置相对分方向的改善区间跨零。单比例与逐位置的直接比较由 795 事后补充。

[逐例](../../../runs/20261221/EXP-INV-775_202612211025/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-775_202612211025/verified.sha256)

[方案](../../../experiments/research/EXP-INV-775-共享比例新起点调频.md) · [统计](../../../runs/20261221/EXP-INV-775_202612211025/metrics.json)
