---
title: EXP-INV-710 从局部几何预测换位交互
summary: 联合局部几何和单次响应降低第四带交互误差，第三带变化很小。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-710
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 从局部几何预测换位交互
dataset_scope: 702 的 120 个开发起点分组五折回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-710_202612210712
---

# 从局部几何预测换位交互

在每个起点上先对双换位及 14 个波矢平均，再对起点等权平均。误差和带宽损失单位为归一化频率的百万分之一。最后一列仅在 680 实算过的七臂中选择，按掩膜对应的子集编号去重。

| 交互模型 | 第三带误差 | 第四带误差 | 相对无交互更换设计数 | 七臂平均损失 |
|---|---:|---:|---:|---:|
| 零交互 | 5.66 | 9.94 | 0 | 1.50 |
| 距离分箱 | 5.83 | 10.53 | 8 | 1.50 |
| 距离与局部几何 | 5.63 | 10.06 | 16 | 0.98 |
| 再加单次响应 | 5.67 | 8.79 | 26 | 0.98 |

相对距离分箱，两项平均误差改善的 97.5% 区间为 [0.15, 0.53]、[0.52, 1.47]。距离基线弱于零交互，仍需单独比较。第四带相邻换位按组合平均的绝对误差从零交互的 55.61 降至联合模型的 44.92。七臂回放不能判断全部子集重选后的设计收益。

[折外明细](../../../runs/20261221/EXP-INV-710_202612210712/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-710_202612210712/verified.sha256)

[方案](../../../experiments/research/EXP-INV-710-从局部几何预测换位交互.md) · [统计](../../../runs/20261221/EXP-INV-710_202612210712/metrics.json)
