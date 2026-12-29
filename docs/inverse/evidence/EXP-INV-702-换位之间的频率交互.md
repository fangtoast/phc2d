---
title: EXP-INV-702 换位之间的频率交互
summary: 相邻换位的两两交互较大，全交互修正改变 58 组预测。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-702
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 换位之间的频率交互
dataset_scope: 679 的 120 个起点与固定测点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-702_202612210651
---

# 换位之间的频率交互

对 2,514 种双换位组合，在固定波矢上用同时换位的频移减去两次单独换位的频移。按最近周期距离分组，第三、四带平均绝对交互分别如下，单位为归一化频率的百万分之一。

| 距离（像素） | 组合数 | 第三带 | 第四带 |
|---|---:|---:|---:|
| ≤1 | 264 | 25.72 | 55.61 |
| (1,3] | 414 | 10.37 | 16.00 |
| (3,8] | 505 | 3.40 | 3.94 |
| >8 | 1331 | 1.08 | 1.27 |

相邻改动尤其值得联合求解。加入全部交互后，120 组中 58 组改变首选。需复核新选择的全区带宽，距离分组本身不能确定因果。

[逐组选择](../../../runs/20261221/EXP-INV-702_202612210651/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-702_202612210651/verified.sha256)

[方案](../../../experiments/research/EXP-INV-702-换位之间的频率交互.md) · [统计](../../../runs/20261221/EXP-INV-702_202612210651/metrics.json)
