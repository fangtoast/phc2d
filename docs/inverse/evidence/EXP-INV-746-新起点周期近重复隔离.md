---
title: EXP-INV-746 新起点周期近重复隔离
summary: 新批次与参考库无近重复，八组内部出现近重复，保留 56 个完整组共 336 个起点。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-746
evidence_level: data_acceptance
evidence_date: 2026-12-21
evidence_scope: 新起点周期近重复隔离
dataset_scope: 745 全部 384 个新噪声样本，历史参考按逐位相同去重后为 56,862 个。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-746_202612210844
---

# 新起点周期近重复隔离

按正方形八种对称变换及周期平移搜索，最小异或像素数不超过 81 时标记近重复。发现八对，均来自相同噪声和相同目标下的不同模型，距离 22 至 76 像素。逐例保留 376 个。六例成组后另外排除 40 个同组成员，剩余组数超过预设的 48 组。每个模型和目标组合各保留 56 个。

隔离只覆盖指定参考库与阈值。下一步在新噪声、已有目标上按 747 复核原样，保留全部完整组，不按性能筛选。

[匹配记录](../../../runs/20261221/EXP-INV-746_202612210844/pairs.json) · [参考索引](../../../runs/20261221/EXP-INV-746_202612210844/references.csv)

[逐例](../../../runs/20261221/EXP-INV-746_202612210844/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-746_202612210844/verified.sha256)

[方案](../../../experiments/research/EXP-INV-746-新起点周期近重复隔离.md) · [统计](../../../runs/20261221/EXP-INV-746_202612210844/metrics.json)
