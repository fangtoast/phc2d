---
title: EXP-INV-708 按距离截断交互的排序复核
summary: 相邻交互修正两例排序，更远交互降低预测误差却增加选择损失。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-708
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 按距离截断交互的排序复核
dataset_scope: 680 七臂回放及 699 的 16 处分歧
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-708_202612210702
---

# 按距离截断交互的排序复核

加入最近距离不超过一个像素的 264 个组合后，16 组分歧中，14 点及加密有限元排序均从 14 组正确升至 16 组。两例纠正，未新增错误。扩大范围同样选对这 16 组。

在 120 个起点已算的七臂中按组合去重，比较预测带宽变化的平均绝对误差和相对各组最佳实算方案的平均带宽损失。两项单位均为归一化频率的百万分之一。

| 最大距离（像素） | 额外组合 | 14 点误差 | 全区选择损失 |
|---|---:|---:|---:|
| 无修正 | 0 | 247.05 | 1.50 |
| 1 | 264 | 89.51 | 0.98 |
| 3 | 678 | 50.51 | 2.64 |
| 8 | 1183 | 45.71 | 2.76 |
| 全部 | 2514 | 43.55 | 2.76 |

预测误差更低仍可能选错。应另算重新搜索得到的方案，并在独立起点验证近邻修正。该回放不能确定最佳半径。

[分歧明细](../../../runs/20261221/EXP-INV-708_202612210702/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-708_202612210702/verified.sha256)

[方案](../../../experiments/research/EXP-INV-708-按距离截断交互的排序复核.md) · [统计](../../../runs/20261221/EXP-INV-708_202612210702/metrics.json)
