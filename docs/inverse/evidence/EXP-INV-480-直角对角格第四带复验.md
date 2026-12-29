---
title: EXP-INV-480 直角对角格第四带复验
summary: 第四带复现直角侧格对归一化频降的影响，净增宽仅第二批通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-480
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 直角对角格第四带复验
dataset_scope: 477 的 135 个相同起点，固定各自原第四带谷位，256 网格 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-480_202612201601
---

# 直角对角格第四带复验

在中心的右、下、右下为介质的直角构型中，分别填充右上或左下侧格，按两个方向平均后，135 个起点的第四带归一化频降都增加。按各背景的原场一阶预测归一化。第一批平均增加 0.144，双侧 98.75% 区间 [0.134, 0.153]，第二批增加 0.123，区间 [0.111, 0.135]。

134 个起点在两个方向上都增加。55084 是唯一例外，归一化频降在两侧皆空时为 1.410，填一侧后为 1.498，填另一侧则为 1.402。该例的初始预测量约为 0.000004，微小频差对比值的影响需另行复核。

下表为中心增料引起的第三带实际频降减第四带实际频降，单位为归一化频率的百万分之一。

| 批次 | 侧格皆空 | 填一侧均值 | 两侧都填 | 单侧减皆空，双侧 98.75% 区间 |
|---|---:|---:|---:|---|
| 72 例 | 90.4 | 96.8 | 110.1 | 6.4 [−11.0, 22.6] |
| 63 例 | 82.5 | 114.0 | 152.1 | 31.5 [13.4, 49.1] |

两条带的归一化响应有相同趋势，固定两点净增宽只在第二批通过。应同时考虑原场强度和两个带边的变化。位置由第三带选取，仍需检验其他位置和高分辨率下的适用范围。

[逐例结果](../../../runs/20261220/EXP-INV-480_202612201601/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-480_202612201601/verified.sha256)

[方案](../../../experiments/research/EXP-INV-480-直角对角格第四带复验.md) · [统计](../../../runs/20261220/EXP-INV-480_202612201601/metrics.json)
