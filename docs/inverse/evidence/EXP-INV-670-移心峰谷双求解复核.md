---
title: EXP-INV-670 移心峰谷双求解复核
summary: 移心后四组计算均复现 441348 两种子集改善和全换位退步，仍未打开带隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-670
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 移心峰谷双求解复核
dataset_scope: 三个开发起点五臂，各 24 个共同位置，MPB 与 FEM 各 256、320。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-670_202612210527
---

# 移心峰谷双求解复核

三组旧位置的最大复算误差为 MPB 5.96×10⁻⁸、FEM 零。共同补入移心位置后，256 FEM 重现 668 带宽。下表为相对原样带宽差的四组范围，单位为归一化频率百万分之一。

| 起点 | 全换位 | 12 点子集 | 单补峰 | 同时补峰谷 |
|---|---:|---:|---:|---:|
| 352331 | +618 至 +622 | +443 至 +445 | +655 至 +658 | +655 至 +658 |
| 391488 | +735 至 +742 | +735 至 +742 | +735 至 +742 | +735 至 +742 |
| 441348 | −892 至 −864 | +48 至 +66 | 0 | +141 至 +166 |

441348 的 12 点子集在旧位置被判为退步，加入第四带窗口对应的第三带新峰并移心后，方向稳定转正。同时补峰谷的组合在四组计算中均优于 12 点子集。三组五臂均未开隙。这支持在搜索一个带边时同步检查相邻能带，并保留两个窗口中的竞争点。独立搜索与新起点的收益仍待检验。

[逐组带宽](../../../runs/20261221/EXP-INV-670_202612210527/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-670_202612210527/verified.sha256)

[方案](../../../experiments/research/EXP-INV-670-移心峰谷双求解复核.md) · [统计](../../../runs/20261221/EXP-INV-670_202612210527/metrics.json)
