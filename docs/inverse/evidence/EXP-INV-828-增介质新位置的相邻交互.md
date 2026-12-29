---
title: EXP-INV-828 增介质新位置的相邻交互
summary: 增介质新位置上两种匹配的单点错序为 151 和 128 次，双点降至 1 和 2 次。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-828
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 增介质新位置的相邻交互
dataset_scope: 360 个已知起点，随机新锚点，固定原第四带谷。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-828_202612211449
---

# 增介质新位置的相邻交互

原样、单点、双点及完整四点方案均在同一波矢实算。比较近点和远点时，把锚点一起加入两种方案，便能计入相邻作用。以完整四点方案的排序为准，等接触对照纠正 151 次，新增 197 号一次错序。等界面对照纠正 126 次，25 和 124 号仍错。三例的双点频差绝对值均小于 1.37 个归一化频率百万分之一。

等接触和等界面的平均错序损失分别从 26.918 降至 0.002、从 18.539 降至 0.018。两项降幅的 97.5% 区间分别为 [22.03, 31.97]、[14.85, 22.41]，单位同上。两种对照共享近点和起点，不能合并为独立样本。

双点实算需要额外求解。829 再用全区最低频率判断是否仍能选对，819 另评估从原样场直接预测的效果。

[逐例](../../../runs/20261221/EXP-INV-828_202612211449/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-828_202612211449/verified.sha256)

[方案](../../../experiments/research/EXP-INV-828-增介质新位置的相邻交互.md) · [统计](../../../runs/20261221/EXP-INV-828_202612211449/metrics.json)
