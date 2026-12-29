---
title: EXP-INV-538 双峰分配与单峰追踪的前瞻比较
summary: 等预算双峰补点相对单峰追踪降低第三带峰值误差，但没有比原始 287 点减少开隙符号误判。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-538
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双峰分配与单峰追踪的前瞻比较
dataset_scope: 537 共同有效 74 起点四策略，FEM 各补 16 点，MPB 全区参考
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-538_202612201944
---

# 双峰分配与单峰追踪的前瞻比较

双峰补点对单峰追踪通过预定比较。相对全区 MPB 的第三带峰值平均绝对误差下降 0.00002893，按起点配对自举的 95% 区间为 [0.00001206, 0.00004638]。101974 按 537 保留未决。

| 方法 | 第三带峰值平均绝对误差 | 与 MPB 名义开隙符号不同 |
|---|---:|---:|
| 原始 287 点 | 0.00023007 | 0 |
| 单峰补 16 点 | 0.00025202 | 1 |
| 双峰补 16 点 | 0.00022310 | 0 |

单峰新增的区别来自 38034 关闭交互分支，其 MPB 名义宽度 0.000277 小于保守误差 0.000404。不能认定漏掉了一个可靠开隙。全部 300 个终点中双峰方案只在 36833 的四个分支给出更高的 FEM 峰值，单峰在 130 个终点更高。较高的 FEM 峰值并不保证更接近跨求解器参考。结果仅支持同预算下的误差比较，尚未证明能提高最终设计质量。

[逐例](../../../runs/20261220/EXP-INV-538_202612201944/contrast.csv) · [配对核验](../../../runs/20261220/EXP-INV-538_202612201944/comparison.sha256)

[方案](../../../experiments/research/EXP-INV-538-双峰分配与单峰追踪的前瞻比较.md) · [统计](../../../runs/20261220/EXP-INV-538_202612201944/metrics.json)
