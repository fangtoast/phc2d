---
title: EXP-INV-482 新起点峰位移出四点复验
summary: 原峰移出四点后更新搜索位置在新批十五例中十四例增宽
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-482
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 新起点峰位移出四点复验
dataset_scope: 预选十五个新起点，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-482_202612201606
---

# 新起点峰位移出四点复验

同样从中途结构再交换五步，更新查询点比沿用旧点平均增宽 0.001414，配对 95% 区间 [0.000917, 0.001913]。正宽由 7 增至 9，无损失。14 例增宽，68381 从 −0.001088 降至 −0.001119，未复现开发批全胜。

82982 由 −0.000327 升至 0.002308，111049 由 −0.000489 升至 0.002185。该分组在读取终点前由中途峰位确定。收益限于此组，未计获取中途谱的额外成本。486 全区复核所有终点。

[逐例](../../../runs/20261220/EXP-INV-482_202612201606/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-482_202612201606/verified.sha256)

[方案](../../../experiments/research/EXP-INV-482-新起点峰位移出四点复验.md) · [统计](../../../runs/20261220/EXP-INV-482_202612201606/metrics.json)
