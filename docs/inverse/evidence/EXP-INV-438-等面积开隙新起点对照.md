---
title: EXP-INV-438 等面积开隙新起点对照
summary: 新起点中等面积交换多数双侧改善，对只减法的宽度优势尚不确定
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-438
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等面积开隙新起点对照
dataset_scope: 48 个同分布新起点、192 个终点，192 网格有限点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-438_202612201154
---

# 等面积开隙新起点对照

交换使第三带峰平均下降 0.003302、第四带谷平均上升 0.006366，42/48 例双侧改善，含全部 10 个区内峰标记起点。方向自由法双侧改善 22/48。四法按只增、只减、交换、方向自由排序，新增正宽分别为 21、28、29、29。

交换相对只增的平均宽度差为 0.003223，98.75% 区间 [0.001975, 0.004578]。相对只减有 32 例改善，平均差 0.000859，区间 [−0.000009, 0.001707]。联合判据未通过。保留所有起点和终点做全区复核，检验双侧改善在全区能否保留。

[逐例](../../../runs/20261220/EXP-INV-438_202612201154/contrast.csv) · [校验](../../../runs/20261220/EXP-INV-438_202612201154/verified.sha256)

[方案](../../../experiments/research/EXP-INV-438-等面积开隙新起点对照.md) · [统计](../../../runs/20261220/EXP-INV-438_202612201154/metrics.json)
