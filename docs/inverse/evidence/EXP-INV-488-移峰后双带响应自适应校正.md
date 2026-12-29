---
title: EXP-INV-488 移峰后双带响应自适应校正
summary: 双带自适应校正新增一个正宽，平均增宽区间跨零
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-488
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 移峰后双带响应自适应校正
dataset_scope: 移出四点的 15 个起点，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-488_202612201623
---

# 移峰后双带响应自适应校正

相对直接更新，按残差矩校正后 8 例增宽、7 例退步。平均增宽 0.000051，95% 区间 [−0.000042, 0.000147]。正宽 9 增至 10，27610 由 −0.000075 升至 0.000108，仍接近零。68381 略有改善但未开隙，46240 退步约 0.000362。

不支持用这套全局倍率替代直接更新。应优先检验按位置几何区分的局部响应。

[逐例](../../../runs/20261220/EXP-INV-488_202612201623/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-488_202612201623/verified.sha256)

[方案](../../../experiments/research/EXP-INV-488-移峰后双带响应自适应校正.md) · [统计](../../../runs/20261220/EXP-INV-488_202612201623/metrics.json)
