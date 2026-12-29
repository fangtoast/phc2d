---
title: EXP-INV-614 跨起点全边界响应选址
summary: 74 个起点中 41 个因第二竞争点改变七步终点，另 33 个相同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-614
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨起点全边界响应选址
dataset_scope: 589 的五峰终点排除 269260，74 个已见起点，192 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-614_202612210111
---

# 跨起点全边界响应选址

74 个起点共实算 26,424 次边界单点翻转，三处锚点的基准频率均与 589 一致。单峰与联合方案各完成 518 次换位，均保持 16 对增减料。32 个分片完成，M9 共分配 36.18 核时。

41 对不同终点的起始第三带两点频差中位数为 0.000511，33 对相同终点为 0.004224。竞争点越接近，第二个点越可能改变选址。41 对的联合方案在自己的两点叠加估计上都更优，这与优化目标直接相关。实际带宽要由 615 重新定位峰谷后判断。两点间距按波矢筛选，未确认属于两个不同的局部极大值。

[换位路径](../../../runs/20261221/EXP-INV-614_202612210111/contrast.csv) · [频差诊断](../../../runs/20261221/EXP-INV-614_202612210111/separation.json) · [核验](../../../runs/20261221/EXP-INV-614_202612210111/verified.sha256)

[方案](../../../experiments/research/EXP-INV-614-跨起点全边界响应选址.md) · [统计](../../../runs/20261221/EXP-INV-614_202612210111/metrics.json)
