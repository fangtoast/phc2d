---
title: EXP-INV-534 网格对齐与带宽差翻转
summary: 对角去料的带宽差在半整数网格上的偏移方向跨三档复现，36044 的增宽符号随网格对齐翻转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-534
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 网格对齐与带宽差翻转
dataset_scope: 520 的 51 对固定峰谷，原有效子集 48 对，MPB 128 至 320
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-534_202612201914
---

# 网格对齐与带宽差翻转

192 重算的最大频差为 5.96×10⁻⁸。相对相邻两档整数网格的平均宽度差，224 的偏移与 160 同号 48/48，288 同号 46/48。两项自举 97.5% 区间分别为 [1, 1] 和 [0.875, 1]。160、224、288 的平均绝对偏移为 29.7、20.9、16.1，单位为归一化频率的百万分之一。

| 晶胞 | 128 | 160 | 192 | 224 | 256 | 288 | 320 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 36044 | 122.6 | −58.7 | 92.7 | −33.7 | 86.1 | −11.3 | 81.7 |
| 52034 | 47.9 | 42.9 | 3.4 | 12.0 | −14.1 | −6.9 | −25.3 |

相对 128，三档半整数网格的宽度差翻转分别为 6、5、6 对。整数档 192 无翻转，256 和 320 均有 52034 翻转。仅选整数档也无法保证收敛。36044 的交替变化提示检查周期平移时材料边界相对网格的位置。这里固定原峰谷点，不重新搜索全区，不据此更改 520 的误差判据。

[逐例](../../../runs/20261220/EXP-INV-534_202612201914/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-534_202612201914/verified.sha256)

[方案](../../../experiments/research/EXP-INV-534-网格对齐与带宽差翻转.md) · [统计](../../../runs/20261220/EXP-INV-534_202612201914/metrics.json)
