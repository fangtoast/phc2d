---
title: EXP-INV-858 叠加次序新组检验
summary: 先逐波矢叠加再取峰谷，在增加介质时改善近位中点预测。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-858
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 叠加次序新组检验
dataset_scope: 854 的 366 个起点、两个方向、两种网格
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-858_202612212253
---

# 叠加次序新组检验

给定近四、远四和远二十四三套实算频谱，预测近二十四。293 点下增加介质的平均中点绝对误差从 12.01 降至 9.50，移除从 8.42 降至 8.04，单位为归一化频率的百万分之一。四点及 293 点均仅增加介质通过校正比较。

两次近远换峰都检出且无误报。246 号增加介质时误差从 422.76 降至 7.79，204 号移除时反从 12.28 增至 31.04。两例选址损失均未变化。后续拆解交互，不能据此推断只用原场也能检出。

[逐例](../../../runs/20261221/EXP-INV-858_202612212253/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-858_202612212253/verified.sha256)

[方案](../../../experiments/research/EXP-INV-858-叠加次序新组检验.md) · [统计](../../../runs/20261221/EXP-INV-858_202612212253/metrics.json)
