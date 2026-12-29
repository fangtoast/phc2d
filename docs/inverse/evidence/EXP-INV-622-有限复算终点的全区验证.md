---
title: EXP-INV-622 有限复算终点的全区验证
summary: 方向模型每组复算 32 个位置后，55 组复现全量联合终点，未稳定超过局部几何。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-622
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 有限复算终点的全区验证
dataset_scope: 74 个已见起点，三臂筛选后 74 个新增结构，192 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-622_202612210211
---

# 有限复算终点的全区验证

按起点复用 620 的相同掩膜。比例、几何、方向三种模型的有限复算正宽数分别为 29、28、29。方向法相对前两者和自身不复算的平均宽度差分别为 27.21、13.45、108.66，配对 98.33% 区间为 [12.57,43.90]、[−0.23,28.34]、[72.93,145.92]。单位为归一化频率百万分之一。相对几何法的区间跨零，整组优势未通过。621 的叠加优势只部分保留。

方向模型与全位置实算联合路径在 55 个起点的终点掩膜完全相同，另 19 组有 7 胜、12 负。正宽名单相同，平均宽度差为 −0.84，区间 [−13.16,13.53]，未做等效性检验。新增终点与复用终点的局部采样不同，需独立复核。比例和几何法同样只需 32 个位置，不能将全部位置节省归因于方向学习。

[逐组结果](../../../runs/20261221/EXP-INV-622_202612210211/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-622_202612210211/verified.sha256)

[方案](../../../experiments/research/EXP-INV-622-有限复算终点的全区验证.md) · [统计](../../../runs/20261221/EXP-INV-622_202612210211/metrics.json)
