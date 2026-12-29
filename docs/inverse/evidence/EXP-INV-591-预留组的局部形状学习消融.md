---
title: EXP-INV-591 预留组的局部形状学习消融
summary: 预留组五峰最小有无形状修正均为同样 25 个正宽，平均带宽增量区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-591
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 预留组的局部形状学习消融
dataset_scope: 589 预留组 75 个起点，四臂有无形状学习配对
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-591_202612202316
---

# 预留组的局部形状学习消融

去掉局部形状修正后，单峰、五峰平均、双峰最小和五峰最小依次有 18、23、24、25 个正宽。加回修正后依次为 18、23、25、25。只有双峰新增一个正宽。五峰最小正宽集合完全相同。

预设主比较五峰最小的带宽平均增量为 16.2，起点配对 95% 区间 [−54.3,87.5]，单位为归一化频率的百万分之一。五峰相对单峰的增量在修正前后相差 32.8，区间 [−39.7,104.9]。开发组和预留组均未通过学习增益判据。五峰平均的次要比较虽有增宽，未增加正宽数，不能替代主比较。

独立 MPB 复核 593 用于检验 589 四种选址，不检验此次去修正终点。下一步要把物理场本身的设计能力与学习带来的改进分开，保留无形状修正的多峰对照。

[逐例](../../../runs/20261220/EXP-INV-591_202612202316/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-591_202612202316/verified.sha256)

[方案](../../../experiments/research/EXP-INV-591-预留组的局部形状学习消融.md) · [统计](../../../runs/20261220/EXP-INV-591_202612202316/metrics.json)
