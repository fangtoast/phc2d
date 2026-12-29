---
title: EXP-INV-497 预留起点移峰与增料复验
summary: 99 个独立起点均完成匹配，两邻增料的第三带平均频降在两档网格约高两成。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-497
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 预留起点移峰与增料复验
dataset_scope: 496 全部 99 个 B3–B4 TE 起点，中途峰位单格增料，两档 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-497_202612201637
---

# 预留起点移峰与增料复验

在中途第三带峰位按 128 网格场能量匹配各一处一邻、两邻增料。192 和 256 网格下，两邻的平均频降分别为一邻的 1.200 和 1.192 倍，分别有 66 和 65 个起点降幅更大。两档平均额外频降为 44.3 和 42.7，配对 98.75% 区间分别为 [27.6, 60.7] 和 [25.7, 59.4]，单位为归一化频率的百万分之一。

扣除粗网格的一阶预测差后，两档区间下端仍为正。按各自细网格原样场能量和频率扣除后，额外频降为 48.7 和 49.1，配对 97.5% 区间分别为 [35.0, 62.3] 和 [35.4, 62.6]。通过预设检验。这里比较固定波矢的频率响应。终点带宽还受峰位转移和第四带谷影响，全部 99 个起点按原顺序进入 498 与 511。

[逐对](../../../runs/20261220/EXP-INV-497_202612201637/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-497_202612201637/verified.sha256)

[方案](../../../experiments/research/EXP-INV-497-预留起点移峰与增料复验.md) · [统计](../../../runs/20261220/EXP-INV-497_202612201637/metrics.json)
