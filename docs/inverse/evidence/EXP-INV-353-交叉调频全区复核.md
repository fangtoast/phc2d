---
title: EXP-INV-353 交叉调频全区复核
summary: 仅能量先选、三圈接手确认 25/64，起点 16 和 28 保持收益，未确认整体优势。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-353
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交叉调频全区复核
dataset_scope: 349 的 119 个不同终点，85 个复用 347，34 个补算
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-353_202612200549
---

# 交叉调频全区复核

[349](EXP-INV-349-分歧后交换调频策略.md) 中仅能量先选、三圈接手的 27 个四点命中，经全区 MPB 确认 25 个，起点 0 的 0.49 被推翻，另一个未决。与全程仅能量相比，无论共同未决结构如何判定，净增均为 2。与全程三圈相比，未决取不同结果时净差在 −3 到 +1 之间。

| 分歧时与后续策略 | 确认开隙 | 确认命中 | 未决 |
|---|---:|---:|---:|
| 三圈、三圈 | 39 | 24 | 5 |
| 三圈、仅能量 | 35 | 23 | 5 |
| 仅能量、三圈 | 38 | 25 | 1 |
| 仅能量、仅能量 | 38 | 23 | 1 |

各行 64 个请求，所有确认命中的裕量均大于两项误差之和。在 0.44 上，起点 16 只有仅能量先选、三圈接手命中，裕量 0.003001。起点 28 只要后续用三圈都命中。29 个完整起点上，交叉方案相对全程三圈和全程仅能量分别多命中 1 和 2 个，描述性 95% 区间均含零。下一步需查清起点 0 的四点漏差。

M9 作业 8838461 补算 34 个终点。WSL 复核 256 项频率映射及两批原始谱。组合来自同批四点筛选，仅作开发解释。

起点 0 的两个误报可在[同一次 MPB 求解的频谱](../../../runs/20261220/EXP-INV-353_202612200549/edgecheck.csv)中复现。四点上带边分别为 0.497125 和 0.495283，加密后降至 0.488192 和 0.484705，均低于各自的下带边。四点漏掉了决定上带边的波矢，导致对 0.49 的误报。

[方案](../../../experiments/research/EXP-INV-353-交叉调频全区复核.md) · [指标](../../../runs/20261220/EXP-INV-353_202612200549/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-353_202612200549/cases.csv) · [核验](../../../runs/20261220/EXP-INV-353_202612200549/design.sha256)
