---
title: EXP-INV-602 内部竞争峰的共同网格复算
summary: 269260 补齐共同内部测点后，120 种组合全部负宽，撤回自适应重搜的 94 个名义正宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-602
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 内部竞争峰的共同网格复算
dataset_scope: 269260 的 120 种等面积组合，原 427 点加 38 个共同位置
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-602_202612210019
---

# 内部竞争峰的共同网格复算

补点前，94 个第三带峰落在 X 的结构均为正宽，其余 26 个内部峰结构均为负宽。加入共同网格后，内部峰在全部 120 例中均高于 X，第四带谷仍在 M。原先的完全对应来自漏峰，不能作为开隙规律。最优改为 17，宽度 −0.000051。39 和 119 的宽度分别为 −0.000143、−0.000363，不再有开闭差异。

595 分方向终点 3 从 +0.000480 改为 −0.000155。该例不再支持分方向新增正宽。599 对此例按 427 点估计的损失也需上调。MPB 复核独立保留，未检查的起点不能据此批量改判。603 对相同位置的换位效应重新估计。

[共同网格逐例](../../../runs/20261221/EXP-INV-602_202612210019/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-602_202612210019/verified.sha256)

[方案](../../../experiments/research/EXP-INV-602-内部竞争峰的共同网格复算.md) · [统计](../../../runs/20261221/EXP-INV-602_202612210019/metrics.json)
