---
title: EXP-INV-326 独立短名单验证
summary: 完整邻域在 192 组中保留 176 个最优修改，前三名损失未稳定低于仅能量与原公式。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-326
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 独立短名单验证
dataset_scope: 304 后 32 个起点，增减各三档共 2965 个修改
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-326_202612200322
---

# 独立短名单验证

在 [325](EXP-INV-325-等预算候选短名单.md) 冻结的排序规则下，每组只复核前三名。损失为组内最优四点带宽减名单内最优带宽，单位为归一化频率的百万分之一。

| 方法 | 平均损失 | 保留最优组数 | 可展宽组数 |
|---|---:|---:|---:|
| 原公式 | 111.80 | 172 | 169 |
| 仅能量 | 96.05 | 175 | 169 |
| 加介质占比 | 93.31 | 176 | 170 |
| 完整邻域 | 98.06 | 176 | 170 |

完整邻域相对仅能量的损失差为 +2.01，起点配对 97.5% 区间 [−8.53, 16.56]。相对原公式为 −13.74，区间 [−36.23, 0.00]。未通过两项均稳定降低的判据。随机三项的期望损失为 3440.11，四种规则的均值均更低。只比较同池四点 FEM，另见 [344 全边界选址](EXP-INV-344-全边界主动选址.md)。

M9 作业 8836624，WSL Ubuntu meep_env 核对原场、候选、排序与摘要。[方案](../../../experiments/research/EXP-INV-326-独立短名单验证.md) · [统计](../../../runs/20261220/EXP-INV-326_202612200322/shortlist.json) · [核验](../../../runs/20261220/EXP-INV-326_202612200322/ranking.sha256)
