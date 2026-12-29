---
title: EXP-INV-467 邻接降幅新起点复核
summary: 新起点有 66 组匹配，两邻位置的平均第三带频降在细网格上比一邻大 32%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-467
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻接降幅新起点复核
dataset_scope: 466 的 67 个新起点，B3–B4 TE 中间结构第三带峰位 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-467_202612201512
---

# 邻接降幅新起点复核

67 个新起点中有 66 组满足原场能量匹配，覆盖率 98.5%。两邻增料引起的第三带频降更大。下表以归一化频率的百万分之一计，校正量为两邻减一邻再扣除一阶预测差。

| 网格 | 一邻降幅 | 两邻降幅 | 原始差及 98.75% 区间 | 128 场校正后差及 98.75% 区间 | 同网格场校正后差及 97.5% 区间 |
|---|---:|---:|---:|---:|---:|
| 192 | 195.0 | 260.3 | 65.4 [47.8,83.8] | 65.6 [48.1,83.8] | 69.3 [53.7,85.3] |
| 256 | 196.6 | 260.0 | 63.4 [45.5,82.1] | 63.6 [46.0,82.1] | 69.1 [53.5,85.2] |

主检验与同网格校正均通过。256 网格实算 54/66 组同向，同网格校正后 56/66 组同向。比值从 464 的 1.24 变为 1.32，支持方向迁移，系数仍有变化。保留 468 预设的 1.24，不按本次结果调参。472 检验局部场的变化。

[逐例配对](../../../runs/20261220/EXP-INV-467_202612201512/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-467_202612201512/verified.sha256)

[方案](../../../experiments/research/EXP-INV-467-邻接降幅新起点复核.md) · [统计](../../../runs/20261220/EXP-INV-467_202612201512/metrics.json)
