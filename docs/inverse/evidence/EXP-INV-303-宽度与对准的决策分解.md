---
title: EXP-INV-303 宽度与对准的决策分解
summary: 按场预测最大化目标裕量可改善四点裕量，但两档覆盖得分均下降。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-303
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 宽度与对准的决策分解
dataset_scope: 302 的 32 个起点，双目标、两个第二步状态等权，四点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-303_202612200147
---

# 宽度与对准的决策分解

交换相对减料的裕量优势来自中心更接近目标。每步 32、64 像素两档，交换的平均半宽分别少 0.000316、0.000429，中心绝对偏差却分别减少 0.003165、0.005570。目标裕量等于半宽减中心绝对偏差。这里用同一状态下的两个真实动作作差。

基于原场预测，在交换、增料、减料和保留原样中选最大裕量。每档 128 次选择来自 32 个起点的双目标和两个第二步状态。按起点配对，括号为 98.75% 区间。

| 每步像素 | 相对固定交换的裕量差 | 相对原覆盖排序的裕量差 | 覆盖次数，裕量法与原排序 | 平均覆盖相对带宽，裕量法与原排序 |
|---|---|---|---|---|
| 32 | 0.001809 [0.001473, 0.002168] | 0.002276 [0.001700, 0.002861] | 115 与 115 | 0.04932 与 0.05647 |
| 64 | 0.002464 [0.001908, 0.003028] | 0.003183 [0.002110, 0.004310] | 116 与 116 | 0.05513 与 0.06442 |

四点开发比较达到裕量验证条件。宽带目标下原覆盖排序仍占优。下一步在独立起点上冻结两种选法，同时检查全区带边、裕量与覆盖带宽。现有数据不能证明跨结构泛化或学习模型贡献。

[方案](../../../experiments/research/EXP-INV-303-宽度与对准的决策分解.md) · [逐例](../../../runs/20261220/EXP-INV-303_202612200147/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-303_202612200147/metrics.json)
