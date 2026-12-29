---
title: EXP-INV-686 差异换位全区复查
summary: 574974 的第三带峰移至内部时，原来两个固定位置的频率顺序可以保持不变。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-686
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 差异换位全区复查
dataset_scope: 517466 与 574974 两个起点共八个特选互换，192 FEM 全区离散搜索。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-686_202612210606
---

# 差异换位全区复查

574974 五峰端点的第三带最高频出现在 (0, −0.5)。将新增介质从 (44,9) 移至 (51,52) 后，原附加点仍比原峰低 0.000248，但搜索最高点已移至 (−0.1875, −0.028409) 附近。两个固定位置的排序遗漏了这次转移。以下为零起始行列，带宽均为归一化频率差。

| 574974 五峰端点的改动 | 固定点估计增量 | 全区重搜增量 | 带宽 |
|---|---:|---:|---:|
| 原样 | 0 | 0 | 0.002309 |
| (5,28) → (51,52) | +0.000176 | +0.000169 | 0.002478 |
| (44,9) → (51,52) | +0.000279 | +0.000275 | 0.002584 |

第二对换位使第三带峰值下降 0.000316，第四带谷值也下降 0.000041，净带宽提高约 11.9%。同一落点对应两种不同收益。517466 四峰端点移动 (58,53) 至 (0,16) 后，最高点从 (0, −0.5) 移至 (−0.5, 0)，但带宽仅增加 0.000010，仍然闭隙。

八个特选互换的改善方向都保留，不能据此估计未选位置的成功率。应独立核验 574974 的峰位置和增量，再区分撤销位置和新增位置的作用。该结果不修改 672 的主比较。

[逐项分解](../../../runs/20261221/EXP-INV-686_202612210606/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-686_202612210606/verified.sha256)

[方案](../../../experiments/research/EXP-INV-686-差异换位全区复查.md) · [统计](../../../runs/20261221/EXP-INV-686_202612210606/metrics.json)
