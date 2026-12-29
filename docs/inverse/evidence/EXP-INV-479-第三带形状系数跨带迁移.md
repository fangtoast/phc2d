---
title: EXP-INV-479 第三带形状系数跨带迁移
summary: 第三带学到的局部形状系数降低了两点宽度误差，第四带降幅优势未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-479
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 第三带形状系数跨带迁移
dataset_scope: 470 与 473 的 78 对已知起点，按起点留一回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-479_202612201559
---

# 第三带形状系数跨带迁移

从另 77 对第三带频降中学到形状系数，应用到留出起点的两条带。单位为归一化频率的百万分之一。

| 方法 | 第四带频降平均绝对误差 | 两点净宽度变化平均绝对误差 | 平均选择损失 |
|---|---:|---:|---:|
| 一阶原场 | 27.93 | 43.62 | 12.66 |
| 邻接均值 | 23.23 | 40.59 | 10.26 |
| 局部形状 | 20.07 | 26.44 | 6.79 |

形状模型的净宽度误差相对原场和邻接均值的差，双侧 98.75% 区间分别为 [−24.49, −11.03] 和 [−20.12, −9.02]。第四带频降的对应区间为 [−18.48, 0.85] 和 [−8.68, 1.65]，两项均跨零，未通过联合判据。

选择损失按保留原样、两个增料动作中最好的实算宽度减所选宽度计算。位置按第三带选定，峰谷固定。当前支持在本批检验净效果的价值，尚不能确认跨带迁移和多步设计优势。

[逐例留一](../../../runs/20261220/EXP-INV-479_202612201559/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-479_202612201559/verified.sha256)

[方案](../../../experiments/research/EXP-INV-479-第三带形状系数跨带迁移.md) · [统计](../../../runs/20261220/EXP-INV-479_202612201559/metrics.json)
