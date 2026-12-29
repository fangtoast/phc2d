---
title: EXP-INV-456 位置替换效应的跨结构学习
summary: 八组留一时，几何与场联合模型未超过更新点的物理响应规则。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-456
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 位置替换效应的跨结构学习
dataset_scope: 453 八组，按起点留一的有限点开发回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-456_202612201415
---

# 位置替换效应的跨结构学习

每组分别选一对增料和减料位置，各取正反宽度增量的较小值，再按组等权平均。单位为归一化频率的百万分之一。

| 方法 | 平均收益 |
|---|---:|
| 均匀随机期望 | −42.05 |
| 旧点物理规则 | −51.90 |
| 更新点物理规则 | 41.53 |
| 仅局部几何 | −0.14 |
| 仅场 | −2.07 |
| 几何与场联合 | −18.37 |
| 事后最优 | 186.56 |

联合模型相对更新点规则仅在 1/8 组更好，三项比较区间均跨零，未通过预设判据。36 号中更新点规则选中最佳增料搭配，旧点规则选中最佳减料搭配。当前数据不足以证明局部填充和边界密度能稳定改善选址。八组的训练集重叠，不把区间解释为独立泛化结论。

[逐组选择](../../../runs/20261220/EXP-INV-456_202612201415/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-456_202612201415/verified.sha256)

[方案](../../../experiments/research/EXP-INV-456-位置替换效应的跨结构学习.md) · [统计](../../../runs/20261220/EXP-INV-456_202612201415/metrics.json)
