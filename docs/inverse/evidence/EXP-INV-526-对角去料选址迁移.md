---
title: EXP-INV-526 对角去料选址迁移
summary: 从原始少量双格样本估计的方向权重在两批起点上都使平均选址损失增加。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-526
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角去料选址迁移
dataset_scope: B3–B4 TE，中途晶胞 49 和 66 个，固定第四带谷，双网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-526_202612201840
---

# 对角去料选址迁移

按 18 个起点拟合的方向权重约为 0.38。对其余 115 个起点，在场能量排名前四的对角格对中选择一个去料。256 网格相对四选一最优升幅的平均损失，在 494 批由 12.92 增至 24.72，在 511 批由 11.73 增至 16.88，单位均为归一化频率的百万分之一。54 次改选中 23 次更好、31 次更差。

192 网格同样退步，两批两档的升幅差区间均跨零。现有系数未通过迁移判据。527 将直接用四个候选之间的差异重新拟合，属于已知结果后的探索。

[逐例](../../../runs/20261220/EXP-INV-526_202612201840/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-526_202612201840/verified.sha256)

[方案](../../../experiments/research/EXP-INV-526-对角去料选址迁移.md) · [统计](../../../runs/20261220/EXP-INV-526_202612201840/metrics.json)
