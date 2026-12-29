---
title: EXP-INV-504 峰位条件校正的新批检验
summary: 新增三个正宽都在四点外峰组，但两组平均收益差的区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-504
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 峰位条件校正的新批检验
dataset_scope: B3–B4 TE，498 的全部 99 个独立起点，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-504_202612201648
---

# 峰位条件校正的新批检验

中途第三带峰落在四个固定点的 51 组中，直接更新和形状校正均有 49 个正宽。四点外的 48 组中，正宽从 27 增至 30。外组峰值平均降低 0.000849，第四带谷也降低 0.000667，抵消大部分增宽。

仅在四点外校正比直接更新平均增宽 0.000088，配对 97.5% 区间为 0.000021 至 0.000154，比全用形状校正平均少 0.000079。外组减内组的形状收益差为 0.000030，区间为 −0.000175 至 0.000235，未通过预设判据。保留全组比较，继续检验两条带分别校正能否减少谷值损失。

[逐例](../../../runs/20261220/EXP-INV-504_202612201648/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-504_202612201648/verified.sha256)

[方案](../../../experiments/research/EXP-INV-504-峰位条件校正的新批检验.md) · [统计](../../../runs/20261220/EXP-INV-504_202612201648/metrics.json)
