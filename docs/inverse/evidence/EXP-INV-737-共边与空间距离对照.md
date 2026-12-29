---
title: EXP-INV-737 共边与空间距离对照
summary: 控制像素距离及组外接触后，内部共边仍改善频移预测。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-737
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 共边与空间距离对照
dataset_scope: 384 个定向生成起点，4608 次四像素修改。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-737_202612210821
---

# 共边与空间距离对照

以六对像素周期距离的倒数平方和衡量聚集。保留聚集和组外介质接触时，加入内部共边使中心频移平均绝对误差从 109.97 降至 104.07，改善区间为 [1.97,9.84]。保留聚集和内部共边时，加入组外接触使中心误差从 109.36 降至 104.07。五点和带宽误差也均通过预定比较。

只用两类接触特征的中心误差为 102.59，再加入距离的改善区间跨零。单位均为归一化频率的百万分之一。下一步拆分总界面变化与共边。

[逐例](../../../runs/20261221/EXP-INV-737_202612210821/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-737_202612210821/verified.sha256)

[方案](../../../experiments/research/EXP-INV-737-共边与空间距离对照.md) · [统计](../../../runs/20261221/EXP-INV-737_202612210821/metrics.json)
