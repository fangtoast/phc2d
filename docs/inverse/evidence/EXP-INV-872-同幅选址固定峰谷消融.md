---
title: EXP-INV-872 同幅选址固定峰谷消融
summary: 固定方向和改动量后，跟踪竞争峰谷改善连续评分，新增开隙为零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-872
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 同幅选址固定峰谷消融
dataset_scope: 862 同组 366 个起点，有限元配对消融。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-872_202612220414
---

# 同幅选址固定峰谷消融

只跟踪原始最高峰与最低谷时，开隙、调准、覆盖分别为 247、75、156 个。允许五峰五谷竞争时为 247、76、156 个。两种方法开隙的起点完全相同，新增调准的一个来自 0.44 组。

跟踪竞争峰谷使非负相对带宽平均增加 0.00007545，组重抽校正区间为 [0.00002465, 0.00014307]。246 个共同开隙起点的中心绝对误差平均减少 0.00001086，命中加权带宽平均增加 0.00003243。三项均通过预设连续比较。该消融固定修改方向及幅度，无法解释 871 相对同幅总场的全部增益。下一步应区分按上下带响应差选址与单纯按能量选址。

[逐例](../../../runs/20261222/EXP-INV-872_202612220414/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-872_202612220414/verified.sha256)

[方案](../../../experiments/research/EXP-INV-872-同幅选址固定峰谷消融.md) · [统计](../../../runs/20261222/EXP-INV-872_202612220414/metrics.json)
