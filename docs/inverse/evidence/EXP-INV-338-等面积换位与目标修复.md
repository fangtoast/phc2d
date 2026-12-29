---
title: EXP-INV-338 等面积换位与目标修复
summary: 等量增减各 16 像素能定向改变两点排序，但该动作未覆盖 0.44。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-338
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等面积换位与目标修复
dataset_scope: 300 请求 8 规模 64 的 SS 和 UU 终点，原差异区与新边界的干预，FEM 和五点 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-338_202612200424
---

# 等面积换位与目标修复

## 等面积终点有哪些几何差异

[337](EXP-INV-337-同源带边迁移误差分解.md) 中请求 8 的 B4 最低点由 M 转至 Γ 附近。两终点各有 2532 个介质像素，但都未覆盖 0.44。SS 和 UU 的加密采样裕量分别为 −0.001872、−0.004271。原样 SS 的 B3 最高点在 X，已经高于目标。

| 周期四邻接统计 | SS | UU |
|---|---:|---:|
| 介质连通块 | 7 | 2 |
| 最大介质块像素 | 2525 | 2531 |
| 空气连通块 | 4 | 2 |
| 最大空气块像素 | 1305 | 1563 |

从 SS 到 UU，53 个移除像素分成 20 块，最大块 21 个像素。53 个新增像素分成 33 块，最大块 7 个像素。这些几何差异尚未与具体频移建立因果联系。

## 如何区分带边换位与实际修复

在原差异区拆分等量增减，并在排除这些位置的边界上另选新位置。后者有 213 个可增料像素和 218 个可减料像素。根据 SS 的场分别尝试提高 B4 两点竞争差、降低 X 点 B3 频率，以及增大目标裕量。主比较固定在原差异区各增减 16 像素，使用 32 个随机对照和反向选择。作业 8837382 使用 16 核 73 秒。定向修改的 FEM 竞争差为 0.002529，反向为 −0.006882，32 个随机对照最大为 −0.000896。主比较通过。五点 MPB 也从 SS 的 −0.003885 翻到 0.002307，但 0.44 裕量从 −0.001872 降到 −0.002747。压低 X 点 B3 的方案保持负竞争差 −0.003576，裕量升至 0.000253。

新边界上各增减 16、32 像素也能定向翻转，各 8 像素未翻转。五点名义命中来自原差异区 16、32 和新边界 32 的 X 与联合策略，每档两者掩膜相同，共三个结构。待 [378](../../../experiments/research/EXP-INV-378-换位与调频全区干预.md) 核验全区最低点、覆盖与数值误差。

[逐例](../../../runs/20261220/EXP-INV-338_202612200424/details.csv) · [核验](../../../runs/20261220/EXP-INV-338_202612200424/verified.sha256)

[方案](../../../experiments/research/EXP-INV-338-等面积换位与目标修复.md) · [几何统计](../../../runs/20261220/EXP-INV-338_202612200424/geometry.json) · [终点核对](../../../runs/20261220/EXP-INV-338_202612200424/prepare.log) · [冻结摘要](../../../runs/20261220/EXP-INV-338_202612200424/frozen.sha256)
