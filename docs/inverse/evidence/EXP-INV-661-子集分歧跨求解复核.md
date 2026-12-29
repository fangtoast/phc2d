---
title: EXP-INV-661 子集分歧跨求解复核
summary: 14 个分歧起点在共同位置上跨求解器复现子集对全换位 11 胜 3 负。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-661
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 子集分歧跨求解复核
dataset_scope: 14 个开发起点，51 个掩膜，22 个共同位置，256 与 320 网格 MPB 和 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-661_202612210508
---

# 子集分歧跨求解复核

自由子集相对全换位 11 胜 3 负，相对原样 12 胜 2 负，相对前缀 8 胜 2 负、2 组同掩膜、2 组未决。胜负要求四组带宽差同号且绝对值均大于 10⁻⁵。

311359 满足后续独立搜索的条件。归一化频率百万分之一计，原样宽度 922 至 964，全换位 −131 至 −113，子集 +1163 至 +1307。402834 和 441348 子集相对原样均退步。前者仍开隙，后者原样已闭隙。

各组只对给定位置作交叉复核。662 在这些位置之外用 MPB 独立搜索，检查漏掉的极值能否改变判断。

[逐组带宽](../../../runs/20261221/EXP-INV-661_202612210508/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-661_202612210508/verified.sha256)

[方案](../../../experiments/research/EXP-INV-661-子集分歧跨求解复核.md) · [统计](../../../runs/20261221/EXP-INV-661_202612210508/metrics.json)
