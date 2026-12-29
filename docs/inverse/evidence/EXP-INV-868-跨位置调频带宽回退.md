---
title: EXP-INV-868 跨位置调频带宽回退
summary: 能量差回退在内缩口径下将开隙从 232 恢复至 242，调准仍为 82，未超越已有条件回退。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-868
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨位置调频带宽回退
dataset_scope: 845 的七方案共同有效起点 358 个，72 和 329 未决。短方案允许四点和八点，长方案为原六档方向选择。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-868_202612212335
---

# 跨位置调频带宽回退

能量差和方向差在全部 360 个起点上触发回退 12 和 10 次，均含未决的 329。有效样本中，原六档、条件回退、能量差和方向差的标称开隙依次为 236、245、244、244，内缩后为 232、242、242、240。四法两个口径的调准数均为 82。

能量差对原六档的内缩开隙率提高 2.79 个百分点，校正区间为 1.11 至 5.01 个百分点，共同开隙时平均中心误差增加 0.00000590。与条件回退相比，内缩开隙逐例相同，标称少一个。方向差也未超过条件回退。两项新规则均需先实算短方案，若没有缓存，248 个不同选择的起点需考虑多算短方案的代价。当前保留原条件回退，待新组验证。

[逐例](../../../runs/20261221/EXP-INV-868_202612212335/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-868_202612212335/verified.sha256)

[方案](../../../experiments/research/EXP-INV-868-跨位置调频带宽回退.md) · [统计](../../../runs/20261221/EXP-INV-868_202612212335/metrics.json)
