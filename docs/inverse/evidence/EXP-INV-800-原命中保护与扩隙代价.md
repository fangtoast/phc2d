---
title: EXP-INV-800 原命中保护与扩隙代价
summary: 原命中保护改选五次，保住 154 并保留 39 的扩隙，平均得分未超过方向法。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-800
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 原命中保护与扩隙代价
dataset_scope: 旧组定阈值，783 新噪声数据揭盲后探索。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-800_202612211236
---

# 原命中保护与扩隙代价

旧组余量高估的经验阈值为 0.00050009。119 个原命中全部保留，新增 19 个，达到当前七选一可覆盖的全部 138 个。39 号仍选方案一，154 号保留原样。原命中一律保留和最大余量也覆盖 138 个。

按未覆盖计零，保护法平均相对带宽 2.43100%，高于原命中一律保留的 2.35482% 和最大余量的 2.36631%。方向法为 2.43186%，两者差值区间跨零。未证实优于方向法或与其等效。下一步需在未揭盲起点和更丰富的候选中复核覆盖损失及带宽。

[逐例](../../../runs/20261221/EXP-INV-800_202612211236/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-800_202612211236/verified.sha256)

[方案](../../../experiments/research/EXP-INV-800-原命中保护与扩隙代价.md) · [统计](../../../runs/20261221/EXP-INV-800_202612211236/metrics.json)
