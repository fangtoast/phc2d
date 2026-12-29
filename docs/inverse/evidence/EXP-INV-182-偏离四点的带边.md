---
title: EXP-INV-182 偏离四点的带边
summary: 三个反例在实际带边位置的同点间隔缩小，单独加密方格仍有遗漏。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-182
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 偏离四点的带边
dataset_scope: 181 可判的 1350 个晶胞
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-182_202612191455
---

# 偏离四点的带边

三例中，偏移点的 B3 与 B4 直接间隔均小于参考点的四分之一。这个比例由观察得到。单个波矢的直接间隔与跨波矢的全局带宽不同。

| 索引 | 参考点 | 参考间隔 | 偏移点间隔 | 本例与匹配对照的最小非恒等对称差异 |
|---|---|---:|---:|---:|
| 206 | X | 0.03946 | 0.00257 | 8.30% / 13.53% |
| 774 | M | 0.11845 | 0.02493 | 10.79% / 10.55% |
| 776 | Γ | 0.07974 | 0.01874 | 9.38% / 11.11% |

对称差异是允许周期平移后的掩膜不一致率，对照为同来源、同开闭隙的十个不同组的中位数。三例均无精确非恒等 D4 对称，差异相对对照方向不统一。206 的偏移点 B3、B4 最接近，但没有足够证据认定简并或模式交换。

四点分别并入 9、17、25、33 方格，超容差数从 3 变为 2、2、1、1。206 在 25 与 33 方格的漏差分别为 0.000849、0.001346。网格不嵌套，更密仍可能错过峰顶。下一步提高实空间分辨率并核对局部补点。

首 64 例单进程和四进程结果一致，四进程用时 0.089 秒，单进程 0.162 秒。M9 首次汇总因整数序列化失败，逐例输出完整，仅重建汇总。分配约 0.048 核时。WSL Ubuntu 的 meep_env 核对摘要、源漏差和分组。

[方案](../../../experiments/research/EXP-INV-182-偏离四点的带边.md) · [数据](../../../runs/20261219/EXP-INV-182_202612191455/cases.csv) · [对照](../../../runs/20261219/EXP-INV-182_202612191455/controls.json) · [核验](../../../runs/20261219/EXP-INV-182_202612191455/verification.log)
