---
title: EXP-INV-247 同面积同邻域换位
summary: 在 16 个第 18 步状态中，用场响应从八个匹配位置中选择，实算裕量均高于组内平均。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-247
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 同面积同邻域换位
dataset_scope: 245 完整轨迹第 18 步及两组补充位置，四点 FEM128
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-247_202612192155
---

# 同面积同邻域换位

固定增减数量、修改前材料与两类邻域异相计数后，原动作在 14/16 个状态的实算裕量高于八个匹配修改的均值，平均差 0.001052。37 和 44 例外。只匹配增减数量时平均差为 0.001235。局部计数仍未限定改动的空间排列。

在同一批匹配修改内部，按一阶场响应选出的修改在 16 组均优于组内平均，平均高出 0.000473。重选带边相对固定原极值仅一胜一负，平均低 0.000012。该结果支持继续检验场信息能否指导选址，尚不能归因于重选。

36 的原交换裕量为 0.002956，八个邻域匹配交换仅两个覆盖。40 第 22 步匹配加料有七个覆盖，说明该例对位置更宽容。38 第 24 步所有匹配加料均未覆盖。三例均为已见轨迹诊断，下一步直接设计位置。

[方案](../../../experiments/research/EXP-INV-247-同面积同邻域换位.md) · [逐例](../../../runs/20261219/EXP-INV-247_202612192155/cases.csv) · [明细](../../../runs/20261219/EXP-INV-247_202612192155/detail.csv) · [核验](../../../runs/20261219/EXP-INV-247_202612192155/verification.log)
