---
title: EXP-INV-884 固定波矢响应与极值转移损失
summary: 119 个困难起点的原逐点推荐中，仅 72 号出现固定原峰谷正宽而全区重搜闭隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-884
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 固定波矢响应与极值转移损失
dataset_scope: 849 和 862 的共同网格，2533 个修改，含困难子集 829 个。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-884_202612220838
---

# 固定波矢响应与极值转移损失

293 个条目含 292 个不同波矢。全部修改中，固定原峰谷有 1618 个正宽，重搜后 1617 个，进一步加密未改变数量。竞争损失超过 0.0001 的有 72 个，其中 71 个第三带峰值损失超过该阈值，1 个第四带谷值损失超过阈值。这里计数的是修改，多个修改可来自同一起点。

困难子集 829 个修改中，仅 72 号的第 474 号修改固定原峰谷有正宽。第三带重搜带来 0.00018125 的损失，使带宽从 0.00008557 变为 −0.00009568。其余 118 个起点即使固定原峰谷也没有正宽候选。优先扩大物理响应幅度，保留竞争点检查。该边界案例只在当前有限元网格判定，不能据此断言连续谱或模态身份。

[逐例](../../../runs/20261222/EXP-INV-884_202612220838/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-884_202612220838/verified.sha256)

[方案](../../../experiments/research/EXP-INV-884-固定波矢响应与极值转移损失.md) · [统计](../../../runs/20261222/EXP-INV-884_202612220838/metrics.json)
