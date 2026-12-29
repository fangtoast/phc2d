---
title: EXP-INV-405 临界开隙全区复核
summary: 四点阳性的四个起点中两例全区保守开隙，三法均能实现
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-405
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 临界开隙全区复核
dataset_scope: 404 任一方法四点正宽的四起点，16 项去重 12 结构，全区 MPB 复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-405_202612200952
---

# 临界开隙全区复核

四个原样全区均非正宽，12 个结构全部达到数值门槛。11 和 42 三法均满足保守新增条件。联合与固定峰谷选中同样的两个成功结构，无法归为联合独有收益。该组按四点阳性选择，不能外推总体成功率。

| 起点 | 原样全区宽度 | 联合四点宽度 | 联合全区宽度 | 结论 |
|---|---:|---:|---:|---|
| 11 | −1651 | 923 | 923 | 三法同一终点 |
| 42 | −968 | 2229 | 2229 | 仅压第三带得 1301 |
| 46 | −1333 | 170 | −1333 | 联合保留原样 |
| 48 | −3265 | 214 | −3636 | 联合未开隙 |

宽度为同一 MPB 频谱的归一化频率差乘一百万。46 和 48 的四点误报均来自第三带峰，第四带谷没有额外损失。46 的峰在约 (0.17682, −0.03530)，48 在 (0.235, 0.050)。[404](EXP-INV-404-双峰临界结构开隙.md) 中 48 的四点独有命中不成立。应检验区内峰附近的几何响应。

[逐项](../../../runs/20261220/EXP-INV-405_202612200952/design.csv) · [带边](../../../runs/20261220/EXP-INV-405_202612200952/edges.csv) · [核验](../../../runs/20261220/EXP-INV-405_202612200952/edge.sha256)

[方案](../../../experiments/research/EXP-INV-405-临界开隙全区复核.md) · [统计](../../../runs/20261220/EXP-INV-405_202612200952/metrics.json)
