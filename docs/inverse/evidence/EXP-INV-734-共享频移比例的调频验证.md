---
title: EXP-INV-734 共享频移比例的调频验证
summary: 共享单比例将调频达标从 48 提高到 63，逐位置校准相对分方向比例优势未确认。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-734
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 共享频移比例的调频验证
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，384 个已见生成起点的有限元对照。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-734_202612210814
---

# 共享频移比例的调频验证

原始场能、单比例、按增减方向、再分带号、晶胞内平均、逐位置校准依次达标 48、63、67、62、68、70 个。单比例只用其他噪声组的几何校准预测拟合，在 273 个共同开隙起点上相对原场能降低中心绝对误差 102.76 个归一化频率百万分之一，99.1667% 区间 [39.31,170.77]，新增 19 个达标，失去 4 个。

另外五项比较均未通过。逐位置对分方向的误差降幅为 43.34，区间 [−16.42,106.84]，新增 14 个达标，失去 11 个。736 检验接触信息的增量。

[逐例](../../../runs/20261221/EXP-INV-734_202612210814/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-734_202612210814/verified.sha256)

[方案](../../../experiments/research/EXP-INV-734-共享频移比例的调频验证.md) · [统计](../../../runs/20261221/EXP-INV-734_202612210814/metrics.json)
