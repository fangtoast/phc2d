---
title: EXP-INV-766 固定几何的跨波矢方向干预
summary: 固定同一几何修改和带号，平行占比更高的波矢平均交互频移更高。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-766
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 固定几何的跨波矢方向干预
dataset_scope: 702 单一同向接触的 237 个候选，98 个起点复算 1341 个原样波矢。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-766_202612210954
---

# 固定几何的跨波矢方向干预

交互频移取双换位实算变化减去两次独立变化之和。固定同一修改与带号，在非主极值位置中挑选局部能量比不超过 1.25、沿相邻连线的磁场梯度能量占比相差至少 0.2 的两点。表内为高占比减低占比，单位为归一化频率的百万分之一。

| 位置 | 匹配候选 | 起点 | 平均差 | 98.75% 区间 |
|---|---:|---:|---:|---:|
| 新增第三带 | 106/134 | 55 | 24.12 | [14.98,35.62] |
| 新增第四带 | 98/134 | 51 | 73.81 | [58.03,91.89] |
| 移除第三带 | 86/103 | 60 | 61.00 | [47.92,74.94] |
| 移除第四带 | 77/103 | 57 | 33.98 | [23.92,47.94] |

四组均达到预设条件。固定几何后仍能看到方向关联。改变波矢也改变整体模态，不能把全部差异归因于局部方向。767 检验原带边拟合能否迁移。

[逐例](../../../runs/20261221/EXP-INV-766_202612210954/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-766_202612210954/verified.sha256)

[方案](../../../experiments/research/EXP-INV-766-固定几何的跨波矢方向干预.md) · [统计](../../../runs/20261221/EXP-INV-766_202612210954/metrics.json)
