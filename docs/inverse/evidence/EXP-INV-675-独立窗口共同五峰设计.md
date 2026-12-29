---
title: EXP-INV-675 独立窗口共同五峰设计
summary: 五峰最小在 120 组新起点开隙 38 组，比单峰多六组，三项带宽比较通过有限元判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-675
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 独立窗口共同五峰设计
dataset_scope: 正方晶格 B3–B4 TE 1/8.9，120 个临界起点，四种等面积修改。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-675_202612210538
---

# 独立窗口共同五峰设计

五峰最小按第三带五处候选中最不利的一处选址，保留单峰成功的全部 32 组，并新增 534926、542508、555540、574974、579876、602295 六组。每个方案增减各 16 个像素，在 192 FEM 上分别重搜 427 个位置。带宽为第四带最低频减第三带最高频，允许负值。

| 对照 | 正宽组数 | 五峰最小胜 / 负 | 五峰最小平均带宽增量及 98.33% 配对区间（百万分之一） |
|---|---:|---:|---:|
| 单峰 | 32 | 49 / 5 | +593.14 [388.59, 816.24] |
| 五峰平均 | 33 | 96 / 24 | +460.59 [333.23, 595.82] |
| 双峰最小 | 36 | 18 / 13 | +106.71 [23.60, 217.96] |

五峰最小相对单峰的平均改善中，第三带峰值下降贡献 585.21，第四带谷值上升贡献 7.93，单位同表。优势主要来自限制第三带最高频。在这批按第三带近竞争筛选的起点上通过预设判据，尚待 681、683、684 独立 MPB 复核。574974 的五峰最小带宽为 0.002309，双峰也已开隙，新增峰的单独作用另由 682 检查。M9 分配 81.81 核时。

[逐组带边](../../../runs/20261221/EXP-INV-675_202612210538/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-675_202612210538/verified.sha256)

[方案](../../../experiments/research/EXP-INV-675-独立窗口共同五峰设计.md) · [统计](../../../runs/20261221/EXP-INV-675_202612210538/metrics.json)
