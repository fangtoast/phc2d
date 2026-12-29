---
title: EXP-INV-493 邻近同步修改的响应分解
summary: 加入同步邻格特征后整步宽度误差继续下降
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-493
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻近同步修改的响应分解
dataset_scope: 78 个训练起点、67 个迁移起点的整步频移回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-493_202612201631
---

# 邻近同步修改的响应分解

分带形状加交互后，十三点宽度平均绝对误差从 119.38 降到 104.72，差的 95% 区间 [−24.59, −6.27]，单位为归一化频率的百万分之一。85 个有正交同步邻格的步骤从 135.56 降至 108.55，其余 183 步从 111.87 降至 102.95。

正交同步减料的修正项在第三、四带分别为 −0.140、−0.161。形状系数同时重估，这些参数只能描述组合预测。494 通过保留形状权重并去除交互的对照检验选址。

[逐例](../../../runs/20261220/EXP-INV-493_202612201631/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-493_202612201631/verified.sha256)

[方案](../../../experiments/research/EXP-INV-493-邻近同步修改的响应分解.md) · [统计](../../../runs/20261220/EXP-INV-493_202612201631/metrics.json)
