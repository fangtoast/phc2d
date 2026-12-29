---
title: EXP-INV-822 移除响应的单点与共边分解
summary: 125 号的单点频差为负，共边交互使近点反超，360 个起点上的交互差预测也有改善。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-822
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 移除响应的单点与共边分解
dataset_scope: 360 个生成起点，移除介质，原第四带谷固定波矢。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-822_202612211354
---

# 移除响应的单点与共边分解

125 号近点减远点的频差为 1140.40，单点贡献 −25.39，锚点与候选点的二阶交互差 1057.21，另外两处背景引起的差 108.58。单位均为归一化频率的百万分之一。

360 个起点上，忽略交互、总量法、方向法的二阶交互差绝对误差均值依次为 125.26、38.12、16.99。计入背景后为 123.95、38.10、18.84。方向法对两个对照的四项比较均通过。固定波矢不能判定修改后的全区带边。827 检查相邻作用对选址的影响。

[逐例](../../../runs/20261221/EXP-INV-822_202612211354/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-822_202612211354/verified.sha256)

[方案](../../../experiments/research/EXP-INV-822-移除响应的单点与共边分解.md) · [统计](../../../runs/20261221/EXP-INV-822_202612211354/metrics.json)
