---
title: EXP-INV-443 初始场选择增减料方向
summary: 初始场外推在 45 组中得到 27 个保守正宽，低于等面积交换与方向自由的 28 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-443
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 初始场选择增减料方向
dataset_scope: 439 的 45 组共同有效起点，初始场决策与全区 MPB 终点匹配
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-443_202612201308
---

# 初始场选择增减料方向

48 组中 34、39、42 号原样未决。其余 45 组中，初始场五倍外推选只增 6 次、只减 26 次、交换 13 次。平均有符号宽度 0.002150，27 个保守正宽。等面积交换和方向自由各得 28 个保守正宽。

相对固定交换的平均差为 0.000015，98.75% 区间 [−0.000721, 0.000810]。相对方向自由的平均差为 −0.000509，区间 [−0.000907, −0.000130]。三方向事后最优平均为 0.002903，初始场外推在 21 组中损失宽度。未通过联合判据。

现有证据不支持用首步线性外推锁定五步方向。下一步应分开检查峰位竞争和逐步更新对选址的作用。

[全区逐例对照](../../../runs/20261220/EXP-INV-443_202612201308/dense.csv) · [核验](../../../runs/20261220/EXP-INV-443_202612201308/verified.sha256)

[方案](../../../experiments/research/EXP-INV-443-初始场选择增减料方向.md) · [统计](../../../runs/20261220/EXP-INV-443_202612201308/metrics.json)
