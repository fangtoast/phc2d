---
title: EXP-INV-681 独立窗口跨求解器验证
summary: 末轮组合未增加保守开隙数，带宽微差与有限元方向相反。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-681
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 独立窗口跨求解器验证
dataset_scope: 近竞争的 120 个起点，MPB 独立复算。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-681_202612210549
---

# 独立窗口跨求解器验证

32 片共 155.05 核时。三臂共同有效 117 组，十二点、首轮十四点和末轮十四点均保守开隙 39 组，组别相同。末轮相对十二点和首轮分别有 105 和 107 组相同，带宽均差为 −9.80 和 −7.86 个归一化频率百万分之一，97.5% 区间分别为 [−21.09,−1.55] 和 [−18.13,−1.20]，逐例均未超过合并数值误差。各比较另有一组分歧未决。用共同坐标复查。

[逐例](../../../runs/20261221/EXP-INV-681_202612210549/design.csv) · [核验](../../../runs/20261221/EXP-INV-681_202612210549/design.sha256)

[方案](../../../experiments/research/EXP-INV-681-独立窗口跨求解器验证.md) · [统计](../../../runs/20261221/EXP-INV-681_202612210549/metrics.json)
