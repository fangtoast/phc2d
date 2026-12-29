---
title: EXP-INV-802 单点保护新噪声生成
summary: 64 组共 384 个新噪声晶胞逐位互异，与 745 无逐位重复。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-802
evidence_level: data_acceptance
evidence_date: 2026-12-21
evidence_scope: 单点保护新噪声生成
dataset_scope: 正方晶格 B3–B4 TE 三个生成器、两个已知目标。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-802_202612211238
---

# 单点保护新噪声生成

沿用 745 的训练权重，以新噪声 20268021 生成全部样本，未按物理结果筛选。N40 单卡运行三分钟。输出掩膜和分组已核验。逐位无重复仍可能存在周期等价与近重复，803 另行检查。

[逐例](../../../runs/20261221/EXP-INV-802_202612211238/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-802_202612211238/verified.sha256)

[方案](../../../experiments/research/EXP-INV-802-单点保护新噪声生成.md) · [统计](../../../runs/20261221/EXP-INV-802_202612211238/metrics.json)
