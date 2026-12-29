---
title: EXP-INV-466 邻接规律预留新起点
summary: 131072 个新随机场中四点筛查入围 68 个，去重后保留 67 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-466
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻接规律预留新起点
dataset_scope: 正方晶格 B3–B4 TE，独立周期随机场，64 网格 FEM 四点初筛
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-466_202612201511
---

# 邻接规律预留新起点

连续 131072 个新起点中，68 个符合四点宽度在 (−0.01, 0] 且第三带前两峰相差小于 0.002。与 42522 个参考掩膜和批内前序入围者比较，按周期平移和正方形对称排除 2% 以内的近重复后，保留 67 个，达到预设数量。四点结果只用于筛选。

[467](../../../experiments/research/EXP-INV-467-邻接降幅新起点复核.md) 用这批起点检验邻接降幅，单点无匹配的结构仍进入 [468](../../../experiments/research/EXP-INV-468-邻接校准独立新结构设计.md) 的设计比较。

[起点身份](../../../runs/20261220/EXP-INV-466_202612201511/ids.csv) · [重复核对](../../../runs/20261220/EXP-INV-466_202612201511/pairs.json) · [核验](../../../runs/20261220/EXP-INV-466_202612201511/verified.sha256)

[方案](../../../experiments/research/EXP-INV-466-邻接规律预留新起点.md) · [统计](../../../runs/20261220/EXP-INV-466_202612201511/metrics.json)
