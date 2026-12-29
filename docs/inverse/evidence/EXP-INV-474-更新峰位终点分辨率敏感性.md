---
title: EXP-INV-474 更新峰位终点分辨率敏感性
summary: 固定原峰谷后，78 对均通过 192 至 320 网格检查，仅 13149 保守闭隙转开隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-474
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 更新峰位终点分辨率敏感性
dataset_scope: 460 全部 114 种掩膜，沿用 128 网格峰谷位置的 MPB 分辨率检查。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-474_202612201547
---

# 更新峰位终点分辨率敏感性

在原峰谷位置上用 192、224、256、288、320 五档网格检查，所有掩膜的相邻档带边变化均不超过 0.0005。原分辨率未决的 41946 和 83370 在这组网格上通过。320 网格两点宽度分别为 0.012009 与 0.018011（固定峰位法），均高于符号余量。

| 78 个起点 | 固定峰位法 | 更新峰位法 |
|---|---:|---:|
| 320 网格两点正宽 | 58 | 62 |
| 超过两倍误差和 | 56 | 60 |

13149 从 −0.001972 到 +0.001137，是唯一两端都越过余量且从闭转开的起点。80358 仅更新一端确认正宽。73783 和 85956 更新后分别为 +0.000190 和 +0.000367，均未越过余量。没有保守开隙转闭隙。

本次只检验原峰谷对空间网格的敏感性。细网格其他波矢可能形成新的极值，460 的全区结论仍限于 76 对共同有效结果。

[逐档宽度](../../../runs/20261220/EXP-INV-474_202612201547/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-474_202612201547/verified.sha256)

[方案](../../../experiments/research/EXP-INV-474-更新峰位终点分辨率敏感性.md) · [统计](../../../runs/20261220/EXP-INV-474_202612201547/metrics.json)
