---
title: EXP-INV-580 分带接触效应的跨求解器检验
summary: 97 个起点的接触效应在 MPB 三档分辨率均复现，增料主要抬第三带，去料主要压第四带。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-580
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 分带接触效应的跨求解器检验
dataset_scope: 578 的 97 个起点，固定原峰谷，互补掩膜
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-580_202612202236
---

# 分带接触效应的跨求解器检验

在同一批起点、掩膜和固定波矢上，MPB 192、256、320 三档均通过四项预设检验。下表为 320 下高接触减低接触的平均变化，括号内为配对 98.75% 区间，单位为归一化频率的百万分之一。

| 改变接触的一侧 | 第三带 | 第四带 | 两点频差 |
|---|---:|---:|---:|
| 增料 | +90.9 [42.6,141.1] | +6.2 [−3.5,16.5] | −84.7 [−135.3,−36.8] |
| 去料 | −6.0 [−12.3,0.2] | −164.9 [−253.3,−84.8] | −158.8 [−244.9,−82.1] |

从 256 到 320，两侧平均频差效应变化均不足 0.5 个上述单位。与 578 的 FEM 相比，两侧分别有 87、95 个起点的频差效应同号且非零。跨求解器复现支持分带响应，但仍是相同结构的固定测点对照，不能推出对每个结构有效或提高全区开隙率。设计效果见 579。

[对照](../../../runs/20261220/EXP-INV-580_202612202236/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-580_202612202236/verified.sha256)

[方案](../../../experiments/research/EXP-INV-580-分带接触效应的跨求解器检验.md) · [统计](../../../runs/20261220/EXP-INV-580_202612202236/metrics.json)
