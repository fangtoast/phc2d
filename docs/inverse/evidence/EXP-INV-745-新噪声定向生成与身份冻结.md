---
title: EXP-INV-745 新噪声定向生成与身份冻结
summary: 三个模型在新噪声下生成 384 个不同掩膜，均与 703 逐位不同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-745
evidence_level: data_acceptance
evidence_date: 2026-12-21
evidence_scope: 新噪声定向生成与身份冻结
dataset_scope: B3–B4 TE，两个已见目标与三个固定权重，共 64 个共享噪声组。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-745_202612210841
---

# 新噪声定向生成与身份冻结

N40 生成全批，WSL 核对部署版本、三份权重、噪声编号、目标、连续值与零阈值掩膜。没有按性能过滤。逐位不同仍可能是同一结构的平移或对称变换，下一步按 746 与历史库及批内早先样本比较。此处不判定物理达标。

[逐例](../../../runs/20261221/EXP-INV-745_202612210841/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-745_202612210841/verified.sha256)

[方案](../../../experiments/research/EXP-INV-745-新噪声定向生成与身份冻结.md) · [统计](../../../runs/20261221/EXP-INV-745_202612210841/metrics.json)
