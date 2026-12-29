---
title: EXP-INV-320 独立双目标全区复核
summary: 全区配对的 26 个起点上，两档裕量选择均胜过覆盖与固定交换，覆盖带宽得分较低。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-320
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 独立双目标全区复核
dataset_scope: 306 前 32 个起点，256 个状态，1012 个不同结构，B3–B4 TE 1/8.9
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-320_202612200236
---

# 独立双目标全区复核

16 片 MPB 核验 9285 个阶段、2161352 个波矢记录，M9 作业 8836369 分配约 788.65 核时。22 个结构未决，19 个采样误差超限，3 个分辨率误差超限。全部动作和两档均有效的 26 个起点进入配对，每档 104 个请求。冻结 [306](EXP-INV-306-独立起点双目标裕量选择.md) 的推荐，不用全区结果改选。

| 每步像素 | 对覆盖规则的裕量增量 | 对固定交换的裕量增量 | 裕量与覆盖规则命中 | 两法覆盖相对带宽得分 |
|---|---:|---:|---:|---:|
| 32 | 3274 [2610, 3865] | 2113 [1790, 2406] | 93 与 92 | 6.04% 与 6.77% |
| 64 | 4467 [3453, 5538] | 2981 [2343, 3633] | 92 与 92 | 6.56% 与 7.64% |

增量单位为归一化频率的百万分之一，括号为起点配对 98.75% 区间。四项通过。相对四点预测，两档裕量法的平均裕量在全区分别降低 0.001140 和 0.001028。固定交换相对减料的半宽贡献为 −0.000346、−0.000702，对准贡献为 +0.002620、+0.004755。

全样本每档 128 次，依次列名义命中、扣除误差后命中、未决。32 像素裕量法为 101、101、3，覆盖法为 99、99、4。64 像素裕量法为 102、100、3，覆盖法为 101、99、3。另见 [379 未决复核](../../../experiments/research/EXP-INV-379-独立双目标未决复核.md) 与 [380 对称覆盖](EXP-INV-380-调频与对称覆盖范围.md)。

[分片](../../../runs/20261220/EXP-INV-320_202612200236/shard_ledger.csv) · [逐项](../../../runs/20261220/EXP-INV-320_202612200236/cases.csv) · [计分摘要](../../../runs/20261220/EXP-INV-320_202612200236/design.sha256)

[方案](../../../experiments/research/EXP-INV-320-独立双目标全区复核.md) · [统计](../../../runs/20261220/EXP-INV-320_202612200236/metrics.json)
