---
title: EXP-INV-254 独立终点带边追踪
summary: 四轮优先追踪限制侧降低平均带边漏差，四种策略均有四次虚假覆盖。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-254
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 独立终点带边追踪
dataset_scope: 242 冻结的 16 个预留母系，243 全区 MPB 结果
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-254_202612192215
---

# 独立终点带边追踪

同一批 238 个可判结构上，44 点均匀、单轮自适应、两轮、四轮追踪的超限数分别为 40、45、43、33，平均最大带边漏差分别为 0.000585、0.000587、0.000473、0.000304。四轮在该批的平均误差和超限数最低，虚假覆盖数仍为 4。继续检查两侧误差对目标裕量和带宽的影响。

母系等权超限率依次为 15.86%、17.85%、17.12%、13.73%。后三组相对均匀分别修正 0、2、13 例，新增 5、5、6 例。

[方案](../../../experiments/research/EXP-INV-254-独立终点带边追踪.md) · [统计](../../../runs/20261219/EXP-INV-254_202612192215/metrics.json) · [逐例](../../../runs/20261219/EXP-INV-254_202612192215/cases.csv) · [核验](../../../runs/20261219/EXP-INV-254_202612192215/verification.log)
