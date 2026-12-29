---
title: EXP-INV-859 原场预警第三带峰换位
summary: 方向模型检出 42 次第三带换峰中的 36 次，较总量模型多检出一次。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-859
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 原场预警第三带峰换位
dataset_scope: 366 个起点的 1464 条二十四点修改，近远与增减分别统计
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-859_202612212257
---

# 原场预警第三带峰换位

全部新峰都在原五峰的距离阈值内。峰差报警、总量模型和方向模型分别检出 20、35、36 次，误报 28、5、5 次。方向模型的平衡准确率为 92.68%，优于峰差报警，相对总量的校正区间下界为零，联合判据未通过。

两模型的检出差异来自 246 号增加介质的近位修改。方向法漏报集中在 12、78 号移除与 322 号增加，每例近远均漏。下一步检查局部交互能否解释 246 号。

[逐例](../../../runs/20261221/EXP-INV-859_202612212257/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-859_202612212257/verified.sha256)

[方案](../../../experiments/research/EXP-INV-859-原场预警第三带峰换位.md) · [统计](../../../runs/20261221/EXP-INV-859_202612212257/metrics.json)
