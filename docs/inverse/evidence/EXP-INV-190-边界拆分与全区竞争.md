---
title: EXP-INV-190 边界拆分与全区竞争
summary: 全区有限网格支持 774 的 B4 最低点转向 M，另外两例仍在四点外。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-190
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 边界拆分与全区竞争
dataset_scope: 三例九个完整结构及十二个单项干预，TE 有限元
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-190_202612191548
---

# 边界拆分与全区竞争

774 的 B4 最低点在削弱方案中落在 M。以原偏移点相对 M 的优势为正，原样为 0.000473，只移除 (3,8) 的介质变为 −0.003259，只在 (11,20) 添入变为 −0.001385，联合后为 −0.005125。移除项贡献较大，但两个单项都足以逆转这两点的排序。单项仅验证两点。

| 案例 | 原样相对四点优势 | 增强方案 | 削弱方案 |
|---|---:|---:|---:|
| 774 | 0.000473 | 0.002067 | 0 |
| 206 | 0.008685 | 0.010507 | 0.007208 |
| 776 | 0.002197 | 0.002590 | 0.001394 |

206 与 776 的 B3 最高点仍在四点外。774 增强方案的 B4 最低点在 (−0.255,0.005)，直接间隔 0.024389。削弱后 M 处直接间隔为 0.116704，比较位置随之改变，不能解释成全局带隙增量。

M9 32 核 42 秒。64 网格扫描与四轮局部细化合计 1903 个结构位置组合，128 网格复核四点、原偏移点及候选。WSL 核验全区网格覆盖、摘要与竞争值。连续极值、模式重叠及新极值的 MPB 加密检查仍待完成。

[方案](../../../experiments/research/EXP-INV-190-边界拆分与全区竞争.md) · [结果](../../../runs/20261219/EXP-INV-190_202612191548/metrics.json) · [核验](../../../runs/20261219/EXP-INV-190_202612191548/verification.log)
