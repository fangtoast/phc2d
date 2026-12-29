---
title: EXP-INV-885 等面积加料与去料的方向判断
summary: 原场能量差在 1464 对等面积加减料中选对相对带宽较大者 1405 次。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-885
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 等面积加料与去料的方向判断
dataset_scope: 854 开发组 366 个起点，每例四对固定二值材料的像素修改。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-885_202612220844
---

# 等面积加料与去料的方向判断

每个起点有两档面积和两种接触形式。按拟加料区第三带峰减第四带谷的归一化局部梯度能量、拟去料区反向作差，选择分值高的方向。4 格选对 711/732 对，24 格选对 694/732 对。校正预测共选对 1415 对。原场差分相对固定加料、固定去料、按总场能量选址，平均有符号相对带宽提高 0.003286、0.001870、0.001791，三项校正区间下界均为正。

差分选出的 908 个正宽实例中有 24 次从原样闭隙转为开隙，总场选出的 887 个正宽实例中有 18 次。这里按配对计数，同一起点重复出现，不代表独立新结构数。方向仅在给定的一对候选上比较。连续边界迁移由 886 和 887 检验。

[逐例](../../../runs/20261222/EXP-INV-885_202612220844/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-885_202612220844/verified.sha256)

[方案](../../../experiments/research/EXP-INV-885-等面积加料与去料的方向判断.md) · [统计](../../../runs/20261222/EXP-INV-885_202612220844/metrics.json)
