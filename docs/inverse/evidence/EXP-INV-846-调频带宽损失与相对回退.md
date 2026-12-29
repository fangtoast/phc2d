---
title: EXP-INV-846 调频带宽损失与相对回退
summary: 条件回退保留六档的 82 次调准，内缩开隙数从 240 恢复到 242。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-846
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 调频带宽损失与相对回退
dataset_scope: 845 同批 358 个共同有效起点，事后开发回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-846_202612212138
---

# 调频带宽损失与相对回退

235 个改变方案的起点上，四八和六档的带宽平均绝对误差分别为 0.000298 和 0.000342，两者之间带宽变化的平均绝对误差为 0.000180。116 的四八方案已有 0.000413 的带宽高估，六档后高估略降，实际剩余带宽不足以抵御数值内缩。301 的第三带峰低估、第四带谷高估，带宽高估从 0.001204 扩大到 0.001510，标称已闭隙。

当六档预测未调准且预测带宽不足正值四八带宽一半时，回退四例。内缩后相对四八，调准从 42 增至 82，共同开隙样本中心误差平均下降 0.001862，校正区间为 0.001637 至 0.002073。相对原六档，中心误差平均增加 0.000020，未通过增益判据。无条件减半回退丢掉 133，过度保守回退损失四次调准。下一步在全新生成组中预先固定规则并复核。

[逐例](../../../runs/20261221/EXP-INV-846_202612212138/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-846_202612212138/verified.sha256)

[方案](../../../experiments/research/EXP-INV-846-调频带宽损失与相对回退.md) · [统计](../../../runs/20261221/EXP-INV-846_202612212138/metrics.json)
