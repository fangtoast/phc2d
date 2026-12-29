---
title: EXP-INV-867 闭隙回退新组验证
summary: 固定路径上加入带宽判断保住 7 个带隙，未优于典型宽度变化。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-867
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 闭隙回退新组验证
dataset_scope: 854 的 366 个新起点中，227 个选定的四点结构开隙
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-867_202612212334
---

# 闭隙回退新组验证

只追求中心更接近目标时，227 个开隙起点有 218 个保持开隙。原场能量差和方向模型都保留 225 个，各多保住 7 个且没有新增闭隙。三者调准数均为 43 个，四点起始为 28 个。

两种判断相对只看中心的比较均通过。开发组中位数也保留 225 个并调准 43 个，两个模型相对它的差异区间均跨零。现有证据支持在此类追加修改中检查带宽，尚不支持为此单独引入更复杂的预测模型。

[逐例](../../../runs/20261221/EXP-INV-867_202612212334/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-867_202612212334/verified.sha256)

[方案](../../../experiments/research/EXP-INV-867-闭隙回退新组验证.md) · [统计](../../../runs/20261221/EXP-INV-867_202612212334/metrics.json)
