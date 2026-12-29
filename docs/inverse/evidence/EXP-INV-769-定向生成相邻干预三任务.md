---
title: EXP-INV-769 定向生成相邻干预三任务
summary: 逐点方向修正相对线性改善三项平均得分，未超过原峰谷修正，各方法成功数相同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-769
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 定向生成相邻干预三任务
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，384 个已见生成起点，原样五峰五谷的有限元回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-769_202612211004
---

# 定向生成相邻干预三任务

相对线性叠加，逐点方向法改变扩隙、调频和指定频率扩隙选择分别为 105、143、117 次。平均相对带宽、目标覆盖时相对带宽分别增加 0.00692、0.00472 个百分点。共同开隙 265 个起点的中心绝对误差降低 31.89 个归一化频率百万分之一。三项均通过。相对原峰谷方向法仅改选 1、1、0 次，均未通过。

四法开隙均从 260 到 265，调频达标从 13 到 27，指定频率覆盖从 144 到 165。七个候选的实算可达上限分别为 265、27、166。779 固定这些选择补算更密网格。

[逐例](../../../runs/20261221/EXP-INV-769_202612211004/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-769_202612211004/verified.sha256)

[方案](../../../experiments/research/EXP-INV-769-定向生成相邻干预三任务.md) · [统计](../../../runs/20261221/EXP-INV-769_202612211004/metrics.json)
