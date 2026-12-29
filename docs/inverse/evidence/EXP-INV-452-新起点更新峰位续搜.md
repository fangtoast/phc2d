---
title: EXP-INV-452 新起点更新峰位续搜
summary: 78 个新起点中，更新峰位得到 62 个正宽，沿用旧点得到 58 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-452
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 新起点更新峰位续搜
dataset_scope: B3–B4 TE，448 的 78 个共同起点及两法终点，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-452_202612201355
---

# 新起点更新峰位续搜

在首次等面积交换 40 个像素的基础上再交换 40 个像素，更新峰位比沿用旧点平均多拓宽 0.000288，配对 97.5% 区间为 [0.000079, 0.000521]。30 组改善、6 组退步、42 组相同。相对共同起点，更新法全部改善，平均增加 0.006951，区间为 [0.006116, 0.007870]。通过有限点判据。

这批共同起点按本次 287 点计有 39 个正宽。两法均保留全部 39 个，旧点法新增 19 个，更新法新增 23 个。更新法独有的四个正宽为 13149、73783、80358、85956。73783 仅为 +0.000079。两法均可读取中途频谱，尚未比较获得该频谱的成本。全区复核见 [460 方案](../../../experiments/research/EXP-INV-460-新起点更新与固定峰位全区对照.md)。

[逐例结果](../../../runs/20261220/EXP-INV-452_202612201355/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-452_202612201355/verified.sha256)

[方案](../../../experiments/research/EXP-INV-452-新起点更新峰位续搜.md) · [统计](../../../runs/20261220/EXP-INV-452_202612201355/metrics.json)
