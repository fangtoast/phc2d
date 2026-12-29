---
title: EXP-INV-392 实际竞争点选址全区复核
summary: 四组 Γ 选址均同时实现换位与覆盖，主例分数增量未超过误差和。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-392
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 实际竞争点选址全区复核
dataset_scope: 请求 8 的四组已知五点正例，与 383 对照
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-392_202612200832
---

# 实际竞争点选址全区复核

四个 Γ 联合选址结构均通过全区数值门，第三带最高点在 X，第四带最低点在 Γ。合并已知五点后，M 落后量和 0.44 裕量的较小值均超过自身误差和。表内单位为归一化频率的百万分之一。

| 区域及增减对数 | M 落后量 | 裕量 | 对 Q 方案分数增量 | 新旧误差合计 |
|---|---:|---:|---:|---:|
| 原差异区 32 | 416 | 649 | −117 | 239 |
| 新边界 32 | 194 | 286 | 37 | 106 |
| 新边界 48 | 556 | 487 | 158 | 332 |
| 新边界 64 | 523 | 307 | 59 | 260 |

主例新边界 48 对达到名义改善。三组增加、一组退步，差异均小于两方案误差合计。只有新边界 48、64 两组的 M 落后量超过 0.0005。可以在该请求上兼顾两项要求，尚不能据此优选 Γ 方法。后续须在未参与确定竞争点的起点上验证。

M9 四核 1290 秒。[逐例](../../../runs/20261220/EXP-INV-392_202612200832/design.csv) · [核验](../../../runs/20261220/EXP-INV-392_202612200832/design.sha256)

[方案](../../../experiments/research/EXP-INV-392-实际竞争点选址全区复核.md) · [统计](../../../runs/20261220/EXP-INV-392_202612200832/metrics.json)
