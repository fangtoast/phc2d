---
title: EXP-INV-761 双接触修正与统一筛选对照
summary: 双接触校正减小九例误差，筛选异向接触后与直接排除双接触的选址一致。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-761
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 双接触修正与统一筛选对照
dataset_scope: 702 的 120 个起点、2514 种双换位，已揭盲开发复盘。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-761_202612210935
---

# 双接触修正与统一筛选对照

760 相对线性退步最大的两例分别选中双接触和异向接触。对同时有新增和移除接触的九例，将两个同向模型的预测相加，频宽交互平均绝对误差从 179.49 降到 30.01。例 214001585667 预测 −463.00，实算 −458.74。下列差值均以归一化频率的百万分之一计。

全部起点平均遗憾从 9.37 降至 5.75，再排除异向接触后为 3.12。相同异向筛选下，线性为 15.20，总量校正为 14.81。避开全部接触为 20.19。方向校正对相同筛选的线性胜 19 次负 2 次。保留方向校正同时直接排除双接触，120 次选择完全相同。该批无法区分双接触建模和筛选的设计收益。

规则经过失败案例调整。下一步按 762 锁定预测，在不同类型的相邻干预上检验迁移。[双接触逐例](../../../runs/20261221/EXP-INV-761_202612210935/mixed.csv)

[逐例](../../../runs/20261221/EXP-INV-761_202612210935/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-761_202612210935/verified.sha256)

[方案](../../../experiments/research/EXP-INV-761-双接触修正与统一筛选对照.md) · [统计](../../../runs/20261221/EXP-INV-761_202612210935/metrics.json)
