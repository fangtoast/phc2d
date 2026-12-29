---
title: EXP-INV-427 多组合选址独立起点
summary: 四点正宽的五十八例通过起点隔离，按种子取前四十八例
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-427
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 多组合选址独立起点
dataset_scope: 412 的 65536 个周期场结构，四点正宽组与原临界组不相交
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-427_202612201109
---

# 多组合选址独立起点

复用 412 的 64 网格有限元四点频率，58 个起点呈正宽。以 42338 个参考结构及同批更早入围者为参照，58 个均通过周期平移与方形对称下的 2% 近重复筛查。WSL 按种子重建全部入选掩膜，复查摘要和几何距离。该筛查仅隔离给定参考库。四点正宽不能证明全区开隙。

[428](../../../experiments/research/EXP-INV-428-十六种交换的模态选择.md) 选前 48 个，保留复算后表现不佳的起点。

[起点](../../../runs/20261220/EXP-INV-427_202612201109/ids.csv) · [核验](../../../runs/20261220/EXP-INV-427_202612201109/verified.sha256)

[方案](../../../experiments/research/EXP-INV-427-多组合选址独立起点.md) · [统计](../../../runs/20261220/EXP-INV-427_202612201109/metrics.json)
