---
title: EXP-INV-604 内部峰约束下的组合换位设计
summary: 269260 更换增去料位置后，256 种单次换位中 7 种在共同测点得到正宽。联合优化四步后预测宽度 0.000214。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-604
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 内部峰约束下的组合换位设计
dataset_scope: 单个已知内部峰的起点，固定 38 个测点，256 种位置置换
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-604_202612210024
---

# 内部峰约束下的组合换位设计

以 602 中的组合 17 为参考，38 点实算宽度 −0.000051。最佳单次换位 41 的实算宽度为 +0.000122。将单步的逐点频移相加，联合目标依次选中 41、214、27、243，四步预测 +0.000214。只看 X 和 M 的方案走满八步，原目标预测 +0.002005，但计入内部峰后的预测为 −0.000541。

仅单次换位的 38 点响应已经实算。605 用 MPB 比较起点、最佳单步和两条路径终点，606 以相同全区网格核验中间步骤。按本例的已知竞争区域选点，不能据此推断跨结构性能。

[路径与位置](../../../runs/20261221/EXP-INV-604_202612210024/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-604_202612210024/verified.sha256)

[方案](../../../experiments/research/EXP-INV-604-内部峰约束下的组合换位设计.md) · [统计](../../../runs/20261221/EXP-INV-604_202612210024/metrics.json)
