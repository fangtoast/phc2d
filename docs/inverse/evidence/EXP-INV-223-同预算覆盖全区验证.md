---
title: EXP-INV-223 同预算覆盖全区验证
summary: 直接优化与先调中心再扩隙覆盖相同的 17 组，直接法在共同可判母系上的平均覆盖得分高 0.00844。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-223
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 同预算覆盖全区验证
dataset_scope: 32 个已见随机母系，TE B3–B4，目标 0.44 或 0.49，八步 FEM 推荐与加密 MPB 复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-223_202612192022
---

# 同预算覆盖全区验证

保留直接优化覆盖作为开发基线。31 个共同可判母系中，直接法的覆盖相对带隙得分 14 胜、17 平。平均差为 0.00844，六项比较校正后的同时区间为 0.00289 至 0.01553。用采样和分辨率误差之和收紧覆盖条件，结论不变。

| 八步策略 | 可判 | 确认覆盖 | 可判平均得分 |
|---|---:|---:|---:|
| 直接优化覆盖 | 31 | 17 | 0.06355 |
| 先调中心再扩隙 | 32 | 17 | 0.05339 |
| 调频轨迹按覆盖重选 | 31 | 15 | 0.02563 |
| 按中心选取 | 32 | 16 | 0.02456 |

表中均值分母不同，主比较按同一母系配对。直接法母系 23 和重选法母系 31 未过数值门槛。其余可判推荐中，四点与全区的覆盖判断一致。四策略共 128 条推荐，新增求解 65 个不同结构。

[事后配对分解](../../../runs/20261219/EXP-INV-223_202612192022/paired.log)显示，两法共同覆盖的 17 组中，直接法有 14 组绝对带宽更大，但其中总体有 12 组中心偏差也更大，距最近带边的裕量仅 5 组提高、9 组降低、3 组不变。扩隙收益不能外推为更精确的调频。后续按覆盖、调频和扩隙分别验收。

[方案](../../../experiments/research/EXP-INV-223-同预算覆盖全区验证.md) · [逐例](../../../runs/20261219/EXP-INV-223_202612192022/cases.csv) · [统计](../../../runs/20261219/EXP-INV-223_202612192022/metrics.json) · [核验](../../../runs/20261219/EXP-INV-223_202612192022/verification.log)
