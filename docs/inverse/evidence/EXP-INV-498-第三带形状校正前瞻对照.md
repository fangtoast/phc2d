---
title: EXP-INV-498 第三带形状校正前瞻对照
summary: 99 个独立起点上第三带形状校正通过两项 FEM 对照，正宽数由直接更新的 76 增至 79。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-498
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 第三带形状校正前瞻对照
dataset_scope: B3–B4 TE，497 的全部 99 个独立起点，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-498_202612201638
---

# 第三带形状校正前瞻对照

五步后，直接更新、第三带形状校正、两邻固定倍率分别有 76、79、77 个正宽终点。形状校正相对直接更新平均增宽 0.000167，配对 97.5% 区间为 0.000063 至 0.000269。第三带峰平均下降 0.000500，第四带谷下降 0.000333，前者降幅更大。相对固定倍率平均增宽 0.000111，区间为 0.000020 至 0.000214。两项比较均未丢失正宽，达到预设判据。

20788、59410 在两项对照下均为负宽，形状校正后为正。59410 仅为 +0.00000162。80573 在两种校正下均转正。下一步需以全区 MPB 判断符号和增益是否稳定。

M9 的 32 片全部完成，每片 32 个单线程进程。从首片启动到末片结束共 308 秒，合计 52.99 核时。该耗时不含排队、回传和本地重算检查。

[逐例](../../../runs/20261220/EXP-INV-498_202612201638/contrast.csv) · [分片](../../../runs/20261220/EXP-INV-498_202612201638/sacct.txt) · [核验](../../../runs/20261220/EXP-INV-498_202612201638/verified.sha256)

[方案](../../../experiments/research/EXP-INV-498-第三带形状校正前瞻对照.md) · [统计](../../../runs/20261220/EXP-INV-498_202612201638/metrics.json)
