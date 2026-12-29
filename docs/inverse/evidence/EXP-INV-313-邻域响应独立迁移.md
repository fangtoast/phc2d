---
title: EXP-INV-313 邻域响应独立迁移
summary: 原介质邻域降低新起点带边误差，设计收益待全区验证。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-313
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻域响应独立迁移
dataset_scope: 306 的 256 个状态与 768 个第二步动作
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-313_202612200212
---

# 邻域响应独立迁移

沿用 [306](EXP-INV-306-独立起点双目标裕量选择.md) 的独立起点。加入邻域后，两条带边的平均绝对误差从仅用能量的 0.000917 降到 0.000706，下降 23.1%。完整模型减对照的误差差值如下，单位为归一化频率的百万分之一。

| 对照 | 平均差 | 按起点配对的 99⅙% 区间 |
|---|---:|---:|
| 仅能量 | −211 | [−265, −148] |
| 邻域错位 | −208 | [−291, −132] |
| 去原介质占比 | −119 | [−164, −67] |

三项均支持局部介质信息有助于预测。按覆盖排序，两模型都命中 223 次。按裕量排序，完整模型命中 228 次，仅能量命中 227 次。选法的全区价值由 321 另验。

[更新场分区](../../../runs/20261220/EXP-INV-313_202612200212/zones/metrics.json)中，近邻相对重叠区和远区的平均误差改善分别多 152、110 个百万分之一。三项预设区间下界均正，支持本批近邻贡献较大。开发批次的近邻与远区差异仍不确定。

[动作](../../../runs/20261220/EXP-INV-313_202612200212/actions.csv) · [推荐](../../../runs/20261220/EXP-INV-313_202612200212/choices.csv)

[方案](../../../experiments/research/EXP-INV-313-邻域响应独立迁移.md) · [汇总](../../../runs/20261220/EXP-INV-313_202612200212/metrics.json)
