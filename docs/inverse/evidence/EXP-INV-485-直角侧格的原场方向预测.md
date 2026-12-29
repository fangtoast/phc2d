---
title: EXP-INV-485 直角侧格的原场方向预测
summary: 原场能量帮助选侧，加入方向未优于侧格模型和一阶净增宽
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-485
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 直角侧格的原场方向预测
dataset_scope: 72 组拟合、63 组迁移回放，两点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-485_202612201614
---

# 直角侧格的原场方向预测

在 63 组上，几何、加入两侧能量、再加中心方向的宽度差平均绝对误差依次为 295、176、185，单位为归一化频率的百万分之一。完整模型相对侧格模型差值的 97.5% 区间为 [−2.25, 21.78]，未通过联合判据。完整模型与物理规则均选对 61 组，平均宽度损失分别为 3.43 和 1.35。

完整模型对第三带和第四带归一化响应方向各判对 62 组，但在 55084 上把第四带第一侧减第二侧预测为 −0.00113，实测为 +0.09548。该例两点宽度选择仍正确。保留一阶净增宽作对照，不能把该任务的准确率推广到全区优化。

[逐例](../../../runs/20261220/EXP-INV-485_202612201614/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-485_202612201614/verified.sha256)

[方案](../../../experiments/research/EXP-INV-485-直角侧格的原场方向预测.md) · [统计](../../../runs/20261220/EXP-INV-485_202612201614/metrics.json)
