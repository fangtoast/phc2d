---
title: EXP-INV-285 双带边等预算追踪
summary: 在同一 44 点预算下，两侧均分加密未纠正母系 4，另在 27 发生界内反转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-285
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双带边等预算追踪
dataset_scope: 284 同一批已知频谱，按位置检查两侧损失
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-285_202612200028
---

# 双带边等预算追踪

保留原双方向前 28 点，剩余 16 点分两轮，每轮各在上下带边附近加四点。139 个可判结构的带宽平均高估从 0.000425 升至 0.000653，超过 0.0005 的结构由 27 增至 36，虚假开隙由 1 增至 2。重选法限定面积时，平均决策损失从 0.00002879 升至 0.00004281。固定法限定面积时仍无错误。

母系 4 的固定方案在双方向追踪下只有上带边遗漏，带宽高估 0.001002。重选方案的下、上带边遗漏分别为 0.001493、0.001581，合计高估 0.003074。两方案高估差足以盖过真实的 0.000893 差距。均分后固定方案高估降至 0.000753，重选方案仍高估约 0.003153，排序误差扩大。新增选错的母系 27 真实差为 0.000435，小于保守界 0.001287。

暂不采用均分方案。后续应检验两方案间误差差异是否能预警排序错误。单个已知反例不能证明新选点策略具有普遍优势。

[方案](../../../experiments/research/EXP-INV-285-双带边等预算追踪.md) · [指标](../../../runs/20261220/EXP-INV-285_202612200028/metrics.json) · [极值位置与残差](../../../runs/20261220/EXP-INV-285_202612200028/trace.csv) · [核验](../../../runs/20261220/EXP-INV-285_202612200028/verification.log)
