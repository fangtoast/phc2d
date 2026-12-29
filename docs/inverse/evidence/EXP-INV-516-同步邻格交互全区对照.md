---
title: EXP-INV-516 同步邻格交互全区对照
summary: 全区复核中交互校正的平均增宽在五项比较中均为正，六种方法保守正宽数相同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-516
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 同步邻格交互全区对照
dataset_scope: B3–B4 TE，99 个独立起点，六种方法，MPB 全区复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-516_202612201806
---

# 同步邻格交互全区对照

99 个起点有 8 个至少一项数值未决。其余 91 组的交互校正相对五种对照均有平均增宽。下表单位为归一化频率的百万分之一，区间为配对自举双侧 99.375%。

| 对照 | 平均增宽 | 区间 | 第三带峰下降 | 第四带谷抬升 | 胜 / 负 |
|---|---:|---:|---:|---:|---:|
| 分带校正 | 218 | [107, 358] | −21 | 239 | 63 / 22 |
| 关闭交互 | 222 | [91, 377] | −26 | 248 | 58 / 17 |
| 直接更新 | 404 | [202, 613] | 491 | −87 | 73 / 18 |
| 第三带形状 | 282 | [130, 457] | −4 | 287 | 63 / 28 |
| 两邻倍率 | 343 | [172, 532] | 200 | 143 | 62 / 29 |

相对第三带形状校正，谷值抬升区间为 [135, 448]。相对直接更新，收益主要来自峰下降。交互的正宽数 68，低于第三带形状与关闭交互的 69。六组保守正宽均为 67。全批判据未通过。

20788 在第三带形状和交互下分别为 +181 与 −23，均落在误差界内。78995 的交互结果从 511 的 FEM 正宽变成 MPB 的 −388，误差界 782。两者仍需区分漏采样与求解器差异。532 将在两端带边位置交叉复算。

[逐例](../../../runs/20261220/EXP-INV-516_202612201806/design.csv) · [核验](../../../runs/20261220/EXP-INV-516_202612201806/design.sha256)

[方案](../../../experiments/research/EXP-INV-516-同步邻格交互全区对照.md) · [统计](../../../runs/20261220/EXP-INV-516_202612201806/metrics.json)
