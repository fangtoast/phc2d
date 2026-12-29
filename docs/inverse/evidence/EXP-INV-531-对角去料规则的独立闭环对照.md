---
title: EXP-INV-531 对角去料规则的独立闭环对照
summary: 75 个新起点四组各 55 个正宽。完整交互优于关闭和仅对角，但相对禁止同轮对角去料的区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-531
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角去料规则的独立闭环对照
dataset_scope: B3–B4 TE，75 个独立起点，四策略五轮等面积设计，192 网格 287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-531_202612201907
---

# 对角去料规则的独立闭环对照

四种策略在同一批 55 个起点得到正宽，完整交互没有增加开隙数。它相对关闭交互的带宽收益主要来自抬高第四带谷底，同时第三带峰顶也略升，抵消了部分收益。

下表按起点配对，单位为归一化频率的百万分之一。正值表示前者带宽更大。区间为两万次配对自举的双侧 98.75% 区间。

| 比较 | 均差 | 区间 | 胜 / 负 |
|---|---:|---:|---:|
| 完整相对禁止对角去料 | 35.6 | [−22.9, 118.3] | 33 / 28 |
| 完整相对关闭交互 | 153.7 | [67.7, 261.7] | 47 / 20 |
| 完整相对仅对角交互 | 65.4 | [7.7, 147.2] | 33 / 20 |
| 仅对角交互相对禁止 | −29.8 | [−66.5, −5.0] | 4 / 11 |

完整交互未通过全部三项优势判据。仅对角交互反而弱于直接禁止。保留全部终点交给 537 独立求解，检查 287 点以外的竞争峰是否改变比较。

[逐例](../../../runs/20261220/EXP-INV-531_202612201907/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-531_202612201907/verified.sha256)

[方案](../../../experiments/research/EXP-INV-531-对角去料规则的独立闭环对照.md) · [统计](../../../runs/20261220/EXP-INV-531_202612201907/metrics.json)
