---
title: EXP-INV-594 分方向场响应的跨起点学习
summary: 分方向场响应降低固定六点带宽误差，但竞争位置的相对频移误差没有稳定优于邻居计数。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-594
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 分方向场响应的跨起点学习
dataset_scope: 97 个开发起点拟合，75 个已见迁移起点评价，按起点等权
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-594_202612202350
---

# 分方向场响应的跨起点学习

在已有单峰、平均、双峰、五峰的终点中逐例取最好，开发组最多 30 个正宽，迁移组最多 25 个。后者和双峰、五峰相同。仅在已有四种设计之间改选没有增加迁移组正宽数的空间。

在开发组按起点内的不同掩膜等权拟合，迁移组的结果如下，单位为归一化频率的百万分之一。相对频移为各竞争点与原峰位置的频移差，六点宽度取原谷与五个第三带点中的最高值之差。

| 方法 | 相对频移绝对误差 | 六点宽度绝对误差 |
|---|---:|---:|
| 原场 | 1012 | 1907 |
| 分带缩放 | 744 | 1096 |
| 分增去料 | 689 | 814 |
| 邻居总数 | 644 | 611 |
| 分方向 | 635 | 554 |
| 原形状表 | 686 | 1414 |

相对频移误差的分方向减邻居总数配对 99% 区间为 [−48,24]，主判据未通过。固定点误差不能说明利用该预测优化后的性能。595 在相同预算下生成不同终点并全区复核。

[学习脚本](../../../runs/20261220/EXP-INV-594_202612202350/learn.py) · [逐例](../../../runs/20261220/EXP-INV-594_202612202350/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-594_202612202350/verified.sha256)

[方案](../../../experiments/research/EXP-INV-594-分方向场响应的跨起点学习.md) · [统计](../../../runs/20261220/EXP-INV-594_202612202350/metrics.json)
