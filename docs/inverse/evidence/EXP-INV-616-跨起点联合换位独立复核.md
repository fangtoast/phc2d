---
title: EXP-INV-616 跨起点联合换位独立复核
summary: MPB 复核 74 组均有效，起点、单峰和联合的保守正宽数分别为 24、21 和 29。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-616
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨起点联合换位独立复核
dataset_scope: 614 的 74 个已见起点，复用 593 的同一掩膜，115 个新终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-616_202612210132
---

# 跨起点联合换位独立复核

联合七步相对五峰起点平均有符号宽度增加 0.000821，配对 97.5% 区间 [0.000711,0.000925]。新增 6 个保守正宽，丢失 288541 一例。相对单峰七步平均增加 0.000692，区间 [0.000487,0.000902]，新增 8 例、丢失 0 例。两项通过预设整组判据。M9 分配 73.67 核时。

单峰与联合有 33 组终点完全相同。另 41 组在 615 的 FEM 中联合全部占优，MPB 为 40 胜 1 负。238109 的联合减单峰从 620 的 FEM 正 20 变为 MPB 负 15，远小于两者判定阈值之和 506，单位为归一化频率百万分之一。按宽度差超过两者阈值之和的附加检查，35 组改善，6 组未分出高下，未发现明确退步。这是对已见起点的跨求解器验证。局部采样仍可能遗漏内部峰，不能据此断言每个新结构都有效。

[逐组宽度](../../../runs/20261221/EXP-INV-616_202612210132/design.csv) · [配对检查](../../../runs/20261221/EXP-INV-616_202612210132/pair.json) · [核验](../../../runs/20261221/EXP-INV-616_202612210132/design.sha256)

[方案](../../../experiments/research/EXP-INV-616-跨起点联合换位独立复核.md) · [统计](../../../runs/20261221/EXP-INV-616_202612210132/metrics.json)
