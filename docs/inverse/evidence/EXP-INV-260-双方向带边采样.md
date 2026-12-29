---
title: EXP-INV-260 双方向带边采样
summary: 双方向组带边超限 53 个，保留轴向组的上带边收益，下带边比对角线多 1 个超限。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-260
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 双方向带边采样
dataset_scope: 217 的 530 个开发终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-260_202612192230
---

# 双方向带边采样

511 个可判结构中，双方向组以 44 点取得 53 个带边超限，母系等权超限率 11.62%。与均匀组相比，7 个母系共消除 25 个超限，没有新增。相对原四轮、轴向和对角线分别消除 21、8、14 个，各新增同一个超限。

双方向的上带边超限 27 个，与轴向相同。下带边和目标裕量各 36 个超限，均比对角线多 1 个，未满足同时保留三项收益的预期。平均宽度高估 0.000213，平均裕量高估 0.000107，虚假开隙 5 个，虚假覆盖 0 个。可对照[单方向结果](EXP-INV-258-轴向补点对照.md)。

[新增反例](../../../runs/20261219/EXP-INV-260_202612192230/diagnosis.log)来自母系 16 的候选 252。其下带边约在 (−0.06561, −0.14652)，偏离轴线和对角线。漏差从 0.000239 增至 0.001152。[追踪记录](../../../runs/20261219/EXP-INV-260_202612192230/path_check.csv)显示，原四轮与两种单方向策略从 (0.04, 0.04) 出发。双方向组的初始测点没有该点，从 Γ 出发，测完 44 点时只到达其他三组第 40 点时找到的位置。该结构的全区带隙闭合，各方案均判定目标未覆盖。

[独立验证](../../../experiments/research/EXP-INV-261-独立双方向采样验证.md)使用同一组策略。当前比较只评价开发结构的带边估计。

[方案](../../../experiments/research/EXP-INV-260-双方向带边采样.md) · [逐例](../../../runs/20261219/EXP-INV-260_202612192230/cases.csv) · [分组比较](../../../runs/20261219/EXP-INV-260_202612192230/comparison.json) · [核验](../../../runs/20261219/EXP-INV-260_202612192230/verification.log)
