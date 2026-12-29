---
title: EXP-INV-648 起点终点交叉补峰
summary: 从终点峰谷出发回查起点及联合加密均未纠正误弃。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-648
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 起点终点交叉补峰
dataset_scope: 644 同组 87 例，192 FEM 交叉补查，合并 634 与本轮新增位置评价。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-648_202612210402
---

# 起点终点交叉补峰

仅在起点复算终点两处峰谷、加一轮及两轮局部搜索，分别额外调用 174、2958 和 5958 次波矢求解。三个阶段相对 644 直接方案的带宽平均差均为零，仍拦截 4 例退步、误弃 1 例改善，正宽 35 例，未通过减少误弃的判据。

336855 的估计带宽增量始终为 −0.000866，全区参考为 +0.000208。围绕终点选择的局部窗口加密未解决起点评分偏高。后续应独立定位起点的其他竞争区域，再比较同一预算下改变搜索中心与细化原中心的效果。此处参考仅合并方案中列出的测点，未纳入 647 的子集搜索位置。

[逐例](../../../runs/20261221/EXP-INV-648_202612210402/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-648_202612210402/verified.sha256)

[方案](../../../experiments/research/EXP-INV-648-起点终点交叉补峰.md) · [统计](../../../runs/20261221/EXP-INV-648_202612210402/metrics.json)
