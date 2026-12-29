---
title: EXP-INV-421 等面积增减料的距离与组合预测
summary: 近端组合频率残差约为远端十倍，逐点重选未确认选择优势
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-421
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等面积增减料的距离与组合预测
dataset_scope: 33 个四点临界开发起点，132 对等面积修改，十三点双网格有限元
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-421_202612201051
---

# 等面积增减料的距离与组合预测

在 192 网格上，实际组合频移与两处单向频移之和的平均绝对差，近配为 161.80，远配为 16.40。配对差 145.41，按起点重抽样 97.5% 区间 [121.30,170.96]。单位均为归一化频率的百万分之一。每一对共用同一个增料位置，但换了减料位置，差异可能来自局部几何与场强。[423](../../../experiments/research/EXP-INV-423-交换配对与近端频移衰减.md) 交叉交换减料位置以平衡单向响应。

在原样、单增、单减和组合中，组合只在 6/132 次取得最大宽度。直接叠加带边选对 128 次，逐点叠加再找极值选对 129 次。平均选择损失从 6.04 降至 4.66，减少量区间 [0,5.54] 包含零。两法正宽均为 4 次。固定采用组合的损失为 1034.03。与 418 的选中终点相比，这批未经成功筛选的动作更能体现保留单向修改及原样的价值，但两批的起点、目标和动作也不同。

[逐项](../../../runs/20261220/EXP-INV-421_202612201051/choices.csv) · [核验](../../../runs/20261220/EXP-INV-421_202612201051/verified.sha256) · [供交叉配对验证的近端拟合](../../../runs/20261220/EXP-INV-421_202612201051/slope.sha256)

[方案](../../../experiments/research/EXP-INV-421-等面积增减料的距离与组合预测.md) · [统计](../../../runs/20261220/EXP-INV-421_202612201051/metrics.json)
