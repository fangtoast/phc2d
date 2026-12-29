---
title: EXP-INV-252 三任务终点带边追踪
summary: 四轮追踪的漏差超限数从均匀组的 78 降至 73，新增超限 13 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-252
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 三任务终点带边追踪
dataset_scope: 217 的 530 个开发终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-252_202612192208
---

# 三任务终点带边追踪

530 个终点与 227 没有完全重复的掩膜，但来自同一批开发母系。511 个可判终点中，均匀、单轮、两轮、四轮方案分别有 78、85、85、73 个带边漏差超过 0.0005，均未发现虚假覆盖。

与均匀组相比，四轮追踪使 18 个终点回到阈值内，另有 13 个越过阈值。平均漏差由 0.000444 降至 0.000369，按母系等权的超限率从 16.77% 降至 15.70%。下一步在 243 上独立回放四种固定策略，并单独检验自动选点对修复的作用。

[方案](../../../experiments/research/EXP-INV-252-三任务终点带边追踪.md) · [逐例](../../../runs/20261219/EXP-INV-252_202612192208/cases.csv) · [统计](../../../runs/20261219/EXP-INV-252_202612192208/metrics.json) · [核验](../../../runs/20261219/EXP-INV-252_202612192208/verification.log)
