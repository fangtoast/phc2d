---
title: EXP-INV-547 独立设计终点对齐网格复算
summary: 101974 的固定带边对 160 网格敏感。188 个掩膜在四档对齐网格均未超出 0.0005 的跨度。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-547
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 独立设计终点对齐网格复算
dataset_scope: 537 全部 188 个不同掩膜，固定 128 档峰谷位置，MPB 分辨率复算
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-547_202612202027
---

# 独立设计终点对齐网格复算

101974 的四个策略终点完全相同。其 128、192、256、320 四档带边最大跨度为 0.00007081。160 档相对 128 和 192 均值偏移 0.00048126，远大于 256 至 320 档的 0.00001115，符合网格敏感性判据。全部 188 个掩膜在四档对齐网格的最大跨度均不超过 0.0005。

| 完整交互相对 | 128 平均宽度差 | 320 平均宽度差 | 160 与 128 同向数 | 320 与 128 同向数 |
|---|---:|---:|---:|---:|
| 禁止 | 37.9 | 35.4 | 69 | 73 |
| 关闭 | 162.8 | 156.6 | 73 | 74 |
| 仅对角 | 66.3 | 64.3 | 71 | 74 |

差值以归一化频率的百万分之一为单位。按 537 共同有效的 74 个起点比较，零差在两档均为零时也计为同向。固定位置复算未重新搜索全区极值，原门槛与 101974 未决均保留。对设计决策接近的案例需区分离散化偏差与几何干预。

[逐例](../../../runs/20261220/EXP-INV-547_202612202027/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-547_202612202027/verified.sha256)

[方案](../../../experiments/research/EXP-INV-547-独立设计终点对齐网格复算.md) · [统计](../../../runs/20261220/EXP-INV-547_202612202027/metrics.json)
