---
title: EXP-INV-495 第三带形状选址全区验证
summary: 全区复核有两组未通过数值检查，形状校正与两邻倍率各有 47 个保守正宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-495
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 第三带形状选址全区验证
dataset_scope: B3–B4 TE，484 的 67 个起点，全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-495_202612201634
---

# 第三带形状选址全区验证

197 个不同终点中复用 15 个，新增 182 个。76038 的三个分支和 76149 的两邻倍率分支未通过数值检查。其余 65 组中，直接更新、两邻倍率、第三带形状校正的正宽数分别为 48、50、49，保守正宽数为 44、47、47。

形状校正相对直接更新平均增宽 0.000144，配对 97.5% 区间为 0.000019 至 0.000278。相对两邻倍率平均增加 0.000060，区间为 −0.000015 至 0.000145。全批判据未通过。6297 三项点估计均负，幅度均小于各自误差，闭隙未定。下一步在新起点上检验校正能否稳定超越固定倍率。

[终点](../../../runs/20261220/EXP-INV-495_202612201634/design.csv) · [核验](../../../runs/20261220/EXP-INV-495_202612201634/design.sha256)

[方案](../../../experiments/research/EXP-INV-495-第三带形状选址全区验证.md) · [统计](../../../runs/20261220/EXP-INV-495_202612201634/metrics.json)
