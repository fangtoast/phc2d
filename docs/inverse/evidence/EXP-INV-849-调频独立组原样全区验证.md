---
title: EXP-INV-849 调频独立组原样全区验证
summary: 366 个起点中 222 个开隙，111 个严格覆盖，四点和全区细化判定相同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-849
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 调频独立组原样全区验证
dataset_scope: 三套生成权重的 61 个新噪声组，各目标 183 个结构。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-849_202612212150
---

# 调频独立组原样全区验证

在 B3–B4 的 192 有限元计算中，0.44 组开隙 133 个、覆盖 73 个，0.49 组开隙 89 个、覆盖 38 个。293 点加四轮细化未发现四点之外更高的第三带峰或更低的第四带谷。这项观察仅适用于原样，修改后仍需重新搜索。16 个作业全部完成，合计分配 88.55 核时。后续提取原场，设计比较以独立 MPB 计算为准。

[逐例](../../../runs/20261221/EXP-INV-849_202612212150/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-849_202612212150/verified.sha256)

[方案](../../../experiments/research/EXP-INV-849-调频独立组原样全区验证.md) · [统计](../../../runs/20261221/EXP-INV-849_202612212150/metrics.json)
