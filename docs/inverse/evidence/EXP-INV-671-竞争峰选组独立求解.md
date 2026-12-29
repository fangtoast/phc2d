---
title: EXP-INV-671 竞争峰选组独立求解
summary: 补峰谷相对十二点均值略升，但胜负均未超过双方误差之和。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-671
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 竞争峰选组独立求解
dataset_scope: 正方晶格 B3–B4 TE 1/8.9，87 个开发起点五臂 MPB。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-671_202612210528
---

# 竞争峰选组独立求解

84 组五臂共同有效。补峰谷使相对原样退步从 1 组降至 0，保守开隙与十二点同为 32，达到预设趋势判据。原样保守开隙 26。三个补点方案相对十二点的对比如下。

| 方案 | 带宽平均差（百万分之一） | 胜 / 负 | 超出误差和的胜 / 负 |
|---|---:|---:|---:|
| 补峰 | +5.89 | 2 / 2 | 0 / 0 |
| 补谷 | −1.06 | 1 / 3 | 0 / 0 |
| 补峰谷 | +4.99 | 3 / 5 | 0 / 0 |

原样、十二点、补峰、补谷、补峰谷未决数依次为 1、2、2、1、2。三项比较各排除两组分歧。441348 补峰谷未通过数值门，不能据此确认 669 在该组的改善。669 的补峰谷 7 胜 3 负没有在本次共同有效组中复现，样本集合和波矢搜索均有变化。仅保留开发趋势，新起点按 672 原判据执行。

[逐臂复核](../../../runs/20261221/EXP-INV-671_202612210528/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-671_202612210528/verified.sha256)

[方案](../../../experiments/research/EXP-INV-671-竞争峰选组独立求解.md) · [统计](../../../runs/20261221/EXP-INV-671_202612210528/metrics.json)
