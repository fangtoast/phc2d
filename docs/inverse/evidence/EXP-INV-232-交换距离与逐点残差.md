---
title: EXP-INV-232 交换距离与逐点残差
summary: 扣除单侧动作平均秩效应后，32 个母系中 25 个的最近距离与合成误差呈负相关。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-232
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 交换距离与逐点残差
dataset_scope: 230 全部 512 个组合，四点 FEM128
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-232_202612192056
---

# 交换距离与逐点残差

两处修改越近，逐点合成频率的最大误差往往越大。以两块改动像素中心的最小周期距离衡量远近，母系内平均秩相关为 −0.265。扣除每一个加、减动作的平均秩效应后，相关均值为 −0.313，97.5% 区间为 −0.465 至 −0.151。两处单独修改在同一点同一带的频移乘积绝对值峰值也与误差相关，调整后均值为 0.244，区间为 0.070 至 0.405。

母系 29 的候选 14 两处相距 1 像素，最大频差 0.00421。母系 16 的候选 1 和 5 相距分别为 18 和 23.19 像素，最大频差接近，带宽误差却分别约为 0.000799 和 0.000009。带宽还取决于误差落在哪个带边。距离可作为复算线索，尚不能单独判断选址或推断相互作用的物理成因。

[方案](../../../experiments/research/EXP-INV-232-交换距离与逐点残差.md) · [逐例](../../../runs/20261219/EXP-INV-232_202612192056/cases.csv) · [统计](../../../runs/20261219/EXP-INV-232_202612192056/metrics.json)
