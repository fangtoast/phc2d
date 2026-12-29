---
title: EXP-INV-887 连续边界的三场景开隙验证
summary: 整块改动使标称开隙从 35 增至 37，三场景共同开隙仍为 4 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-887
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 连续边界的三场景开隙验证
dataset_scope: 886 的 34 组 56 个起点，840 个工况组合，697 个新增掩膜。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-887_202612220848
---

# 连续边界的三场景开隙验证

按两带局部能量差选择一块连续的 24 格区域，按同协议加密有限元复算。偏移为介质边界内外各一格，材料固定。下表均以 56 个起点为分母。

| 指标 | 原样 | 两带差分 | 总场 |
|---|---:|---:|---:|
| 标称开隙 | 35 | 37 | 36 |
| 标称覆盖目标 | 21 | 26 | 20 |
| 三种工况各自开隙 | 29 | 34 | 30 |
| 三种工况共同开隙 | 4 | 4 | 2 |
| 三种工况共同覆盖目标 | 1 | 1 | 0 |

相对原样，差分法标称和共同有符号相对带宽平均分别增加 0.01348、0.01141。相对总场分别增加 0.01487、0.01630。四项分组校正区间均为正且开隙数未减，但共同带宽均值仍为 −0.09919。新增标称开隙的 27 和 171 号均为连续去料，至少一项扰动后闭隙。差分法下 34 个三场景各自开隙的起点中，30 个没有共同频率区间。

该结果支持在整块边界修改中使用原场差分筛选，未证明新增共同开隙或制造鲁棒性。按用户要求收尾暂停，恢复后应检验整孔与弧段方案能否直接改善共同频率区间。

[逐例](../../../runs/20261222/EXP-INV-887_202612220848/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-887_202612220848/verified.sha256)

[方案](../../../experiments/research/EXP-INV-887-连续边界的三场景开隙验证.md) · [统计](../../../runs/20261222/EXP-INV-887_202612220848/metrics.json)
