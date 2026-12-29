---
title: EXP-INV-706 定向生成双带竞争场
summary: 384 个生成起点中第三带近竞争 15 例，第四带无近竞争例。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-706
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 定向生成双带竞争场
dataset_scope: 704 的 384 个定向生成起点各五峰五谷
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-706_202612210700
---

# 定向生成双带竞争场

按原样 192 FEM 的相互分离候选点，第三带前两峰间距不超过 0.0005 的共有 15 例，分布在 14 个共享噪声组。目标 0.44 有 9 例，0.49 有 6 例。第四带前两谷无一满足同一门槛。128 FEM 重算 3840 处场能，最大归一化偏差小于 2×10⁻¹³。

近竞争起点占 3.91%。先前按第三带竞争筛选的起点与此次生成样本构成不同。715 可在第三带比较两组接替风险，第四带近组为空，无法估计该项差异。全部起点继续参与三任务设计。

[竞争间距](../../../runs/20261221/EXP-INV-706_202612210700/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-706_202612210700/verified.sha256)

[方案](../../../experiments/research/EXP-INV-706-定向生成双带竞争场.md) · [统计](../../../runs/20261221/EXP-INV-706_202612210700/metrics.json)
