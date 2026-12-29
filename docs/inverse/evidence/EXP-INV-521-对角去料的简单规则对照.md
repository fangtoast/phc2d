---
title: EXP-INV-521 对角去料的简单规则对照
summary: 硬禁止同时对角去料复现重点子组 47/51 个选择，全部决策仍有 47 次分歧。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-521
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角去料的简单规则对照
dataset_scope: 494、511 关闭交互的 166 个起点共 830 个决策状态，仅回放选址
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-521_202612201820
---

# 对角去料的简单规则对照

在固定形状系数上只加入对角去料分带修正，第一批改变 77 次选择，第二批改变 143 次。对应的硬禁止规则复现其中 74 和 128 次，统一系数复现 63 和 87 次。分带修正未改变的 610 步中，硬禁止额外改变 29 步，统一系数额外改变 2 步。没有无解步骤。

519 选出的 51 例中，硬禁止复现 47 例，统一系数复现 30 例；分带修正后 49 例对角去料格对减少，2 例持平。因此不能把这批案例的增宽直接归因于分带参数学习。全体 830 步中，硬禁止与分带有 47 次分歧，统一系数与分带有 72 次分歧。两种简化均未完全复现，522 将检验这些差异对实际带宽的影响。

[逐步选择](../../../runs/20261220/EXP-INV-521_202612201820/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-521_202612201820/verified.sha256)

[方案](../../../experiments/research/EXP-INV-521-对角去料的简单规则对照.md) · [统计](../../../runs/20261220/EXP-INV-521_202612201820/metrics.json)
