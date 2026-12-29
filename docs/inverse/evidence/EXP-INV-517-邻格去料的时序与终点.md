---
title: EXP-INV-517 邻格去料的时序与终点
summary: 两批轨迹中交互校正均减少正交相邻的同步和累计去料格对，仍存在反向个例。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-517
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻格去料的时序与终点
dataset_scope: 494 和 511 的 67 与 99 个起点，五步去料轨迹与 FEM 终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-517_202612201808
---

# 邻格去料的时序与终点

相对拟合后关闭交互，开启交互后，两批每个起点同步去料的共边格对平均分别减少 0.93 和 1.00，累计分别减少 1.25 和 2.01。四项配对 98.75% 区间均排除零。跨步邻接差分别为 −0.33 和 −1.01，第一批区间跨零。最终掩膜中也能看到邻接减少。

第二批 60 个累计邻接减少的起点，第四带谷平均高 0.000367。但 78995 多了三对，带宽仍增加 0.000036。20788 少一对，带宽反而减少 0.000203。分组结果不能证明因果，需核查同一起点第一次选址分歧。

[轨迹](../../../runs/20261220/EXP-INV-517_202612201808/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-517_202612201808/verified.sha256)

[方案](../../../experiments/research/EXP-INV-517-邻格去料的时序与终点.md) · [统计](../../../runs/20261220/EXP-INV-517_202612201808/metrics.json)
