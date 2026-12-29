---
title: EXP-INV-267 母系内带宽差学习
summary: 同母系带宽差的预测误差下降，最优推荐仍未改善。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-267
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 母系内带宽差学习
dataset_scope: 266 同一训练和评价划分，16 个已见评价母系
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-267_202612192305
---

# 母系内带宽差学习

训练母系逐一留出时，三项拟合将带宽差均方根误差从 0.017180 降至 0.009383。四种方法共同可判的 29 组上，选中带宽均值由未校准的 0.016160 降至 0.015335。

| 评价集策略 | 配对均方根误差 | 选中有符号带宽 | 平均相对带隙 |
|---|---:|---:|---:|
| 固定 | 0.021902 | 0.016199 | 3.586% |
| 未校准 | 0.014047 | 0.021391 | 4.297% |
| 分侧缩放 | 0.017991 | 0.017504 | 3.874% |
| 两侧共用权重 | 0.010008 | 0.020070 | 4.063% |
| 三项拟合 | 0.009522 | 0.020399 | 4.102% |

16 组都可判。三项拟合相对未校准改变 4 次选择，母系 32 改善，34、38、47 退步，平均带宽差 −0.000992。34 的退步最大，原锚预测带宽 0.07160，最终只有 0.00343。下一步分解原锚响应误差与竞争损失，检查高估收益的几何来源。结果仅用于方法开发。

[方案](../../../experiments/research/EXP-INV-267-母系内带宽差学习.md) · [留一](../../../runs/20261219/EXP-INV-267_202612192305/loo.json) · [统计](../../../runs/20261219/EXP-INV-267_202612192305/metrics.json) · [推荐](../../../runs/20261219/EXP-INV-267_202612192305/choices.csv) · [核验](../../../runs/20261219/EXP-INV-267_202612192305/verification.log)
