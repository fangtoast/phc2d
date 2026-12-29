---
title: EXP-INV-515 独立形状校正全区复核
summary: 第三带形状校正相对直接更新平均增宽，相对两邻倍率的区间跨零，三种方法保守正宽数相同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-515
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 独立形状校正全区复核
dataset_scope: B3–B4 TE，498 独立 99 个起点，292 个不同终点，全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-515_202612201801
---

# 独立形状校正全区复核

99 个起点中 8 个至少一个分支未通过数值检查，未达到全批判据。其余 91 组中，直接更新、第三带形状校正和两邻倍率分别得到 67、69、68 个正宽，扣除两倍采样与分辨率误差之和后三者均为 67 个。

形状校正相对直接更新平均增宽 0.000122，配对 97.5% 区间为 0.000001 至 0.000237。相对两邻倍率平均增宽 0.000061，区间为 −0.000026 至 0.000150。两项比较都没有从明确负宽变为明确正宽的起点。

| 起点 | 直接更新 | 第三带形状 | 两邻倍率 |
|---|---:|---:|---:|
| 20788 | −0.000257 | +0.000181 | −0.000715 |
| 59410 | −0.000751 | −0.000684 | −0.000777 |
| 80573 | −0.000204 | +0.000410 | +0.000296 |

20788 的形状校正正宽低于误差界 0.000259。59410 三项均为负宽。80573 的两项校正均为保守正宽，直接更新的负宽落在误差范围内。516 将在相同全区条件下检验交互校正能否超过第三带形状校正。

[逐例](../../../runs/20261220/EXP-INV-515_202612201801/design.csv) · [核验](../../../runs/20261220/EXP-INV-515_202612201801/design.sha256)

[方案](../../../experiments/research/EXP-INV-515-独立形状校正全区复核.md) · [统计](../../../runs/20261220/EXP-INV-515_202612201801/metrics.json)
