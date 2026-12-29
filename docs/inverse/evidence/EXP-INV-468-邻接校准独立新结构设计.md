---
title: EXP-INV-468 邻接校准独立新结构设计
summary: 邻接倍率在新批增加两个净正宽，平均增宽未通过联合判据
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-468
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻接校准独立新结构设计
dataset_scope: 67 个新起点，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-468_202612201513
---

# 邻接校准独立新结构设计

直接更新、两邻增料校准、统一校准的正宽数为 50、52、49。两邻校准对直接更新平均增宽 0.000071，97.5% 区间 [−0.000050, 0.000182]，对统一校准为 0.000042，区间 [−0.000041, 0.000118]。

相对直接更新，27610、37658、64229 新增正宽，6297 失去正宽。校准使两邻增料次数由 737 增至 892，第三带峰与第四带谷同步下降，部分抵消。保留固定倍率作对照，另检验局部形状能否提供增益。

[逐例](../../../runs/20261220/EXP-INV-468_202612201513/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-468_202612201513/verified.sha256)

[方案](../../../experiments/research/EXP-INV-468-邻接校准独立新结构设计.md) · [统计](../../../runs/20261220/EXP-INV-468_202612201513/metrics.json)
