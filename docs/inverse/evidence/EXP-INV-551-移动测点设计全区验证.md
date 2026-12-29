---
title: EXP-INV-551 移动测点设计全区验证
summary: MPB 确认 59410 两分支均由闭隙变为保守正宽，跟踪策略未通过相对固定选点的优势判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-551
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 移动测点设计全区验证
dataset_scope: 550 两起点四分支，九个不同新终点，四个原样按掩膜复用
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-551_202612202045
---

# 移动测点设计全区验证

59410 两分支在三种策略下均由负宽转为保守正宽。36833 两分支原有的带隙也进一步增宽。全部 16 项通过数值门，12 个设计与原样的带宽差均超过对应双方保守误差之和。表中是 MPB 全区采样加局部加密的有符号宽度。

| 起点与分支 | 原样 | 固定小邻域 | 跟踪 | 固定大邻域 |
|---|---:|---:|---:|---:|
| 36833 形状 | 0.010399 | 0.013120 | 0.013120 | 0.012998 |
| 36833 完整 | 0.010482 | 0.013169 | 0.013169 | 0.013250 |
| 59410 形状 | −0.000684 | 0.001506 | 0.001520 | 0.001432 |
| 59410 交互 | −0.000532 | 0.001666 | 0.001666 | 0.000905 |

跟踪和固定小邻域的四对终点有三对掩膜相同。59410 形状分支仅相差 0.000014，远小于保守误差。跟踪组未满足两个起点均优于两种固定策略的判据。多步设计在这两个开发起点上的收益不能归于移动测点或外推到其他母系。552 进一步检验是否有单次关键修改。

[逐例](../../../runs/20261220/EXP-INV-551_202612202045/design.csv) · [核验](../../../runs/20261220/EXP-INV-551_202612202045/design.sha256)

[方案](../../../experiments/research/EXP-INV-551-移动测点设计全区验证.md) · [统计](../../../runs/20261220/EXP-INV-551_202612202045/metrics.json)
