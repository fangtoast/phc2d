---
title: EXP-INV-500 等价点换取竞争峰邻域
summary: 替换等价位置后识别 6297 的竞争峰，整体改善集中在少数终点
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-500
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等价点换取竞争峰邻域
dataset_scope: 452、468、478 终点的中途选点回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-500_202612201643
---

# 等价点换取竞争峰邻域

6297 的形状校正终点在保留主峰并补入五点后识别出负宽 −0.000161，直接更新终点保持正宽 0.000508。两者均与 287 点 FEM 相同。形状终点第四带谷比直接更新高 0.000154，但第三带区内峰高 0.000824，净损失约 0.000669。

| 分支 | 有等价点 | 高估减少超过 1e−7 | 平均高估变化，百万分之一 | 假阳性 |
|---|---:|---:|---:|---:|
| 452 更新 | 39/78 | 8 | 393 → 178 | 1 → 0 |
| 468 更新 | 30/67 | 4 | 331 → 116 | 2 → 2 |
| 478 第三带形状 | 30/67 | 4 | 350 → 123 | 2 → 1 |

后两组配对差的 98.33% 区间上端均为零，未通过联合判据。87801 仍误判。新增有效信息可能增加实际计算量。501 比较同为十三种不同位置的选址策略。

[逐例](../../../runs/20261220/EXP-INV-500_202612201643/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-500_202612201643/verified.sha256)

[方案](../../../experiments/research/EXP-INV-500-等价点换取竞争峰邻域.md) · [统计](../../../runs/20261220/EXP-INV-500_202612201643/metrics.json)
