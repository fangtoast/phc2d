---
title: EXP-INV-457 候选位置组合加密检验
summary: 六组筛选组合均优于匹配随机替换，正宽次数相同，36 号仍为负宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-457
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 候选位置组合加密检验
dataset_scope: 453 中六组有候选的位置组合，每组四次匹配随机对照，283 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-457_202612201421
---

# 候选位置组合加密检验

固定撤销位置和替换数量，每组先平均四次结果。六组候选组合的平均有符号宽度均高于匹配随机组合，也均高于原固定点终点。相对随机平均增加 0.000470，配对 97.5% 区间为 [0.000214, 0.000689]。相对旧终点增加 0.000497，区间为 [0.000219, 0.000771]。两法各有 8/24 次正宽，通过本轮宽度判据。

36 号候选组合四次均优于匹配随机，平均多拓宽 0.000776，最终宽度仍在 −0.000146 至 −0.000031。候选由同一结构已知终点的双向干预筛出，只说明已知候选组合有用。跨结构预测仍受 [458](EXP-INV-458-等面积位置评分跨起点迁移.md) 的负结果限制。

[配对结果](../../../runs/20261220/EXP-INV-457_202612201421/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-457_202612201421/verified.sha256)

[方案](../../../experiments/research/EXP-INV-457-候选位置组合加密检验.md) · [统计](../../../runs/20261220/EXP-INV-457_202612201421/metrics.json)
