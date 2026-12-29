---
title: EXP-INV-804 临界保护新组原样全区验证
summary: 新组 360 个原样中 239 个开隙，115 个覆盖目标，10 个开隙且中心误差不超过 0.001。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-804
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 临界保护新组原样全区验证
dataset_scope: 60 组新噪声，0.44 和 0.49 各 180 个起点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-804_202612211241
---

# 临界保护新组原样全区验证

在 0.44 下开隙 125 个、覆盖 65 个，在 0.49 下开隙 114 个、覆盖 50 个。第三带有 10 个全区峰比四点最高值高出超过 1e−8，最大差约 0.017475。第四带无相应偏离。两档网格在本批开隙数与覆盖数相同。

M9 分配 77.74 核时。保留闭隙及全部偏离样本，由 805 提取原场，再冻结 806 与 809 的选址。

[逐例](../../../runs/20261221/EXP-INV-804_202612211241/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-804_202612211241/verified.sha256)

[方案](../../../experiments/research/EXP-INV-804-临界保护新组原样全区验证.md) · [统计](../../../runs/20261221/EXP-INV-804_202612211241/metrics.json)
