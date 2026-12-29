---
title: EXP-INV-433 锁量区内峰选址全区复核
summary: 固定每步增料量后跟踪区内峰在两套日程均改善全区宽度
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-433
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 锁量区内峰选址全区复核
dataset_scope: 15 个开发起点、60 个终点，TE B3–B4 全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-433_202612201130
---

# 锁量区内峰选址全区复核

十三点选址相对四点选址通过两套日程的预定比较。固定每一步增加的像素数后，选址仍然影响结果。

| 增料日程 | 平均宽度差及 97.5% 区间 | 改善／超过双方误差合计 | 正宽 | 保守正宽 |
|---|---|---|---|---|
| 四点法 | 0.001970 [0.001043, 0.003182] | 15／11 | 1 → 1 | 0 → 0 |
| 十三点法 | 0.002907 [0.001610, 0.004461] | 14／13 | 0 → 1 | 0 → 1 |

多数起点仍有能带重叠。后续检验同步移动上下带边能否增加开隙数。两套日程共享起点，不能按 30 个独立样本解释。

[逐例](../../../runs/20261220/EXP-INV-433_202612201130/design.csv) · [校验](../../../runs/20261220/EXP-INV-433_202612201130/design.sha256)

[方案](../../../experiments/research/EXP-INV-433-锁量区内峰选址全区复核.md) · [统计](../../../runs/20261220/EXP-INV-433_202612201130/metrics.json)
