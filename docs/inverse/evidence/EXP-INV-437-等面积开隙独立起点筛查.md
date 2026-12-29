---
title: EXP-INV-437 等面积开隙独立起点筛查
summary: 连续新种子中四十八个双峰临界起点通过近重复检查
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-437
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等面积开隙独立起点筛查
dataset_scope: 65536 个新周期随机场，64 网格 TE B3–B4 四点筛查
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-437_202612201153
---

# 等面积开隙独立起点筛查

在 214000327680 起的 65,536 个种子中，48 个起点的第三带最高两点频差小于 0.002 且四点宽度位于 (−0.01,0]。与 42,396 项参考及本批在先入围者比较，按周期平移与方形对称后像素差不超过 2% 的门槛未发现近重复。保留数超过预设最低 20 个。

[438](../../../experiments/research/EXP-INV-438-等面积开隙新起点对照.md) 使用全部 48 个起点，不根据区内峰再筛选。独立性限于新随机场种子与上述参考范围，此处不判定全区带隙。

[身份](../../../runs/20261220/EXP-INV-437_202612201153/ids.csv) · [核验](../../../runs/20261220/EXP-INV-437_202612201153/verified.sha256)

[方案](../../../experiments/research/EXP-INV-437-等面积开隙独立起点筛查.md) · [统计](../../../runs/20261220/EXP-INV-437_202612201153/metrics.json)
