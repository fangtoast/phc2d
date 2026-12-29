---
title: EXP-INV-628 新起点竞争峰能量
summary: 补查 60 个位置后又发现 3 个更高的第三带峰。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-628
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新起点竞争峰能量
dataset_scope: 626 全部 87 个起点，192 FEM 补点与 128 FEM 场。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-628_202612210233
---

# 新起点竞争峰能量

在原主峰和第四带最低点之外，按周期及反演距离至少 1/8 选出四个竞争峰。补查使 352331、417260、429549 三个编号尾数对应起点的第三带最高值分别增加约 0.001249、0.001713、0.000867。三个起点在 627 中均未发现超过四点最高值的峰。合并两轮离散搜索，44/87 个起点有高于四点的第三带频率，范围限于本批近闭隙筛选。

六处场能归一化最大偏差低于 2×10⁻¹³。按原计划对照单峰、平均、双峰与五峰，不用这三个案例改写选址规则。

[频差](../../../runs/20261221/EXP-INV-628_202612210233/contrast.csv) · [坐标](../../../runs/20261221/EXP-INV-628_202612210233/response.npz) · [核验](../../../runs/20261221/EXP-INV-628_202612210233/verified.sha256)

[方案](../../../experiments/research/EXP-INV-628-新起点竞争峰能量.md) · [统计](../../../runs/20261221/EXP-INV-628_202612210233/metrics.json)
