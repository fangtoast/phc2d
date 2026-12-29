---
title: EXP-INV-505 移峰增宽的跨求解器分解
summary: 两批移峰案例均由第三带峰下降主导增宽，复核批扣减误差后均值区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-505
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 移峰增宽的跨求解器分解
dataset_scope: B3–B4 TE，两批各十五个中途移峰起点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-505_202612201652
---

# 移峰增宽的跨求解器分解

两批 MPB 增宽与 FEM 同号分别为 15 和 14 例。开发批第三带峰平均下降 0.001610，第四带谷下降 0.000279。复核批分别下降 0.001904 和 0.000574。第四带下降抵消了部分收益。

扣减两个终点各自两倍采样与分辨率误差之和后，分别有 10 和 7 例仍增宽。平均净增宽的 95% 区间分别为 [0.000032, 0.000867] 和 [−0.000092, 0.000827]，未通过两批均正的敏感性判据。该扣减不构成严格误差界。

13149 和 111049 分别是两批中明确由闭隙转为开隙的案例。64229 净增宽最大却未达到保守正宽。优先对照三者的几何变化和竞争峰响应。

[逐例](../../../runs/20261220/EXP-INV-505_202612201652/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-505_202612201652/verified.sha256)

[方案](../../../experiments/research/EXP-INV-505-移峰增宽的跨求解器分解.md) · [统计](../../../runs/20261220/EXP-INV-505_202612201652/metrics.json)
