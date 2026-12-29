---
title: EXP-INV-711 几何与单次频移的独立贡献
summary: 局部几何有条件预测收益，联合模型相对零交互仍未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-711
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 几何与单次频移的独立贡献
dataset_scope: 710 五折的固定预测与去几何对照
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-711_202612210713
---

# 几何与单次频移的独立贡献

按起点等权统计两带平均绝对误差的减少量。正值表示左侧模型更好。单位为归一化频率的百万分之一。

| 比较 | 平均改善 | 98.75% 配对区间 |
|---|---:|---:|
| 联合模型相对去几何 | 0.356 | [0.143, 0.574] |
| 联合模型相对去频移 | 0.608 | [0.194, 1.162] |
| 联合模型相对零交互 | 0.563 | [−0.007, 1.300] |
| 去几何相对零交互 | 0.208 | [−0.340, 0.914] |

去除局部几何仍保留距离分箱。几何和单次响应在联合模型中各有贡献，但尚未证实联合模型稳定优于忽略交互。去几何后 22 个起点更换方案，七臂回放平均带宽损失由 0.98 增到 1.61。下一步在全子集推荐方案上实算三种设计，并保留相同方案的起点。

[折外明细](../../../runs/20261221/EXP-INV-711_202612210713/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-711_202612210713/verified.sha256)

[方案](../../../experiments/research/EXP-INV-711-几何与单次频移的独立贡献.md) · [统计](../../../runs/20261221/EXP-INV-711_202612210713/metrics.json)
