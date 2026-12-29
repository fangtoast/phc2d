---
title: EXP-INV-240 偏移带边引导修复
summary: 母系 23 等预算四种搜索选出三个结构，六点引导的估计裕量为 0.001814，待全区复算。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-240
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 偏移带边引导修复
dataset_scope: 227 母系 23 的第 24 步终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-240_202612192128
---

# 偏移带边引导修复

以已知失效位置同时引导生成和评分，第九步推荐的 FEM 裕量为 0.001814。仅用于评分时为 0.000008。四点延长和旋转附加点选中相同结构，各自估计裕量为 0.001595。各组均用 60 次波矢查询，所用测点不同，不能按这些估计判定胜负。

初次内存不足保留四点结果，首次续算因调度器增加核数触发校验。放宽到分配核数足够后补齐三组，保留单线程分片和原查询预算。三次累计约 0.347 核时，超过初估上限 0.34，调整记录见[重试记录](../../../runs/20261219/EXP-INV-240_202612192128/retry.log)。三个唯一结构均交由 [241](../../../experiments/research/EXP-INV-241-偏移修复全区验算.md) 全区验算。已知位置来自前次全区诊断，其成本单列。

[方案](../../../experiments/research/EXP-INV-240-偏移带边引导修复.md) · [推荐](../../../runs/20261219/EXP-INV-240_202612192128/choices.csv) · [统计](../../../runs/20261219/EXP-INV-240_202612192128/metrics.json) · [核验](../../../runs/20261219/EXP-INV-240_202612192128/verification.log)
