---
title: EXP-INV-624 无训练物理筛选对照
summary: 方向模型比两种无训练规则更常复现全位置实算终点，叠加复评通过两项对照。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-624
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 无训练物理筛选对照
dataset_scope: 614 的 74 个已见起点，固定 32 个位置，五折预测与两种能量规则
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-624_202612210228
---

# 无训练物理筛选对照

用相同的三处频率与局部能量预选位置，再按 32 个位置的单点实算响应重新配对。对数能量、逆介电常数相对变化、方向模型依次复现 30、1、55 个全量联合终点。方向法相对两种对照的叠加宽度差分别为 16.09 和 255.88，配对 97.5% 区间分别为 [9.04,24.68] 和 [204.92,310.10]。单位为归一化频率百万分之一。

共享的五峰起点使用了先前的校准。两种对照只在本轮筛选不拟合参数，避免把所有节省都归于学习。叠加复评和全量选址共享单点近似，625 检验组合终点。

[复评路径](../../../runs/20261221/EXP-INV-624_202612210228/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-624_202612210228/verified.sha256)

[方案](../../../experiments/research/EXP-INV-624-无训练物理筛选对照.md) · [统计](../../../runs/20261221/EXP-INV-624_202612210228/metrics.json)
