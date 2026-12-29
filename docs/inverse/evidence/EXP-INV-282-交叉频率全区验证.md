---
title: EXP-INV-282 交叉频率全区验证
summary: 14 个完整母系中，交换的覆盖评分收益在 0.44 高于 0.49，名义与保守均差区间均为正。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-282
evidence_level: physical_validation
evidence_date: 2026-12-20
evidence_scope: 交叉频率全区验证
dataset_scope: 272 与 281 同起点双频率交叉，已见母系
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-282_202612200006
---

# 交叉频率全区验证

[272](EXP-INV-272-多步消融全区验证.md) 的频率和起点绑定。[281](EXP-INV-281-同母系交叉频率.md) 补齐相反目标，31 个不同推荐经 MPB 全区复核。38 的 0.44 禁交换和 40 的 0.49 禁交换未决，按预设排除整个母系。其余 14 组各有两个频率、两种策略。严格覆盖目标才计相对带隙。

| 评分 | 0.44 允许减禁止交换 | 0.49 允许减禁止交换 | 配对差的差与 95% 区间 |
|---|---:|---:|---|
| 名义 | 0.05651 | 0.00853 | 0.04798 [0.01711, 0.08187] |
| 保守 | 0.04368 | 0.00853 | 0.03516 [0.00918, 0.06589] |

0.44 在 34、36、45、46 新增名义覆盖，保守时 46 不再计入。0.49 仅 36 新增覆盖。两频率均未丢失覆盖。母系 45 在 0.44 必须依靠两种策略中的交换版本才命中，0.49 两法都命中且禁交换略好。

这支持同一起点的目标差异影响当前 24 步策略收益。研究问题由已见结果提出，两个频率不足以说明频率越低交换越好，也未分离初始带隙相对目标的位置。WSL 复核 66215 个新增波矢点，并从原带边与新增谱重算 20000 次分层重采样区间。

[方案](../../../experiments/research/EXP-INV-282-交叉频率全区验证.md) · [配对](../../../runs/20261220/EXP-INV-282_202612200006/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-282_202612200006/metrics.json) · [复算](../../../runs/20261220/EXP-INV-282_202612200006/independent.log)
