---
title: EXP-INV-791 频移尺度与覆盖风险
summary: 按频移尺度换算残差后，只有单条历史误差支持的改选从 6 次减为 0 次。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-791
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 频移尺度与覆盖风险
dataset_scope: 384 个开发起点留组诊断，336 个新起点锁定选择。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-791_202612211126
---

# 频移尺度与覆盖风险

各目标、方案与带边内按预测频移绝对值分层，低、高半组的平均绝对误差分别为 0.00004445 和 0.00013122。按尺度换算后，开发集六种修改的覆盖概率均方误差从 0.003978 降至 0.003736。新组相对方向点估计、共享系数、按方案匹配分别改选 5、74、15 次。对单条历史误差的依赖减少也可能源于改选减少。792 另行检验概率误差和实际覆盖带宽。

[逐例](../../../runs/20261221/EXP-INV-791_202612211126/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-791_202612211126/verified.sha256)

[方案](../../../experiments/research/EXP-INV-791-频移尺度与覆盖风险.md) · [统计](../../../runs/20261221/EXP-INV-791_202612211126/metrics.json)
