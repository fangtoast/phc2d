---
title: EXP-INV-251 带边移动追踪
summary: 两种分轮方法均找回母系 23 的下带边，另有带边漏差超限。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-251
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 带边移动追踪
dataset_scope: 227 的 64 个开发终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-251_202612192207
---

# 带边移动追踪

固定 44 点预算后，两轮分别追踪上下带边，或四轮追踪最接近目标限制的一侧，都找到母系 23 的下带边位置 (0.090909, −0.060606)。目标裕量为 −0.001820，纠正了[单轮方案](EXP-INV-250-自动寻找偏移带边.md)的虚假覆盖。

62 个可判终点中，两种方法均有 3 个漏差超过 0.0005，均匀组有 4 个。四轮方法仍漏掉母系 14、29 的完整方法终点和母系 23 的简化方法终点。已知失败例参与方法设计，下一步保持选点规则不变，检查三任务终点。

[方案](../../../experiments/research/EXP-INV-251-带边移动追踪.md) · [逐例](../../../runs/20261219/EXP-INV-251_202612192207/cases.csv) · [统计](../../../runs/20261219/EXP-INV-251_202612192207/metrics.json) · [核验](../../../runs/20261219/EXP-INV-251_202612192207/verification.log)
