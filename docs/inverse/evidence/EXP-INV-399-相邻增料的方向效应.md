---
title: EXP-INV-399 相邻增料的方向效应
summary: 同一空气块内增加两点，沿第三带场梯度较弱的坐标轴排列，四点峰值平均降得更多。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-399
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 相邻增料的方向效应
dataset_scope: B3–B4 开发组，22 个起点，88 块，880 个增料修改，128 网格四点有限元。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-399_202612200928
---

# 相邻增料的方向效应

每块四个位置分别做单点、横向、纵向和对角增料。每种二点排列取两对的平均，四个位置各出现一次。若两点作用可直接相加，横纵平均降频应相同。以原第三带峰位在该块内的横纵梯度分量能量划分强弱轴。

| 降频量，单位为归一化频率的百万分之一 | 强轴 | 弱轴 | 对角 | 强减弱的起点配对 97.5% 区间 |
|---|---:|---:|---:|---:|
| 原第三带峰位 | 502 | 762 | 587 | [−341, −191] |
| 重取四点第三带峰值 | 479 | 706 | 552 | [−301, −163] |

原峰位沿弱轴比单点相加多降 217，沿强轴少降 43。两项主比较通过。重取峰值后 22 个起点中有一个强轴降频更多。按第三带划分强弱轴时，第四带谷值降频差区间跨零。该结果支持局部排列的非加性，尚未确定其模态机制或全区效果。

[400](EXP-INV-400-场方向指导增料选址.md) 检查选址价值。[逐块记录](../../../runs/20261220/EXP-INV-399_202612200928/regions.csv) · [轴交换检查](../../../runs/20261220/EXP-INV-399_202612200928/symmetry.log) · [核验](../../../runs/20261220/EXP-INV-399_202612200928/verified.sha256)

[方案](../../../experiments/research/EXP-INV-399-相邻增料的方向效应.md) · [统计](../../../runs/20261220/EXP-INV-399_202612200928/metrics.json)
