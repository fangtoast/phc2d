---
title: EXP-INV-813 扩展候选保护方案补算
summary: 两项补算的回退方案均覆盖目标，尚待与方向推荐比较。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-813
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 扩展候选保护方案补算
dataset_scope: 四十九选一的三个分歧中需要新增计算的两个回退掩膜。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-813_202612211301
---

# 扩展候选保护方案补算

160 号方案 36 的带隙为 0.438522 至 0.442930，覆盖 0.44。207 号方案 29 的带隙为 0.463886 至 0.492354，覆盖 0.49。两项均按 192 分辨率有限元全区采样及四轮细化核验。

这两例只说明备选方案可覆盖。方向方案分别选择 20 和 43，第三例 280 的备选已有计算安排。814 将核对三个分歧的覆盖及带宽代价，再判断单点否决是否有益。

[逐例](../../../runs/20261221/EXP-INV-813_202612211301/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-813_202612211301/verified.sha256)

[方案](../../../experiments/research/EXP-INV-813-扩展候选保护方案补算.md) · [统计](../../../runs/20261221/EXP-INV-813_202612211301/metrics.json)
