---
title: EXP-INV-772 新起点调频收益拆解
summary: 只改选址达标 58 个，只改数量 52 个，两者一起调整达标 64 个，均未确立全面优势。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-772
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新起点调频收益拆解
dataset_scope: 336 个新起点，六臂交叉对照，增算 305 个掩膜。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-772_202612211015
---

# 新起点调频收益拆解

原数量与原选址、只换位置、只换数量、二者均换分别开隙 234、232、231、232 个，调频达标 51、58、52、64 个。按两种数量设置平均，选址的达标差为 9.5 个。按两种选址设置平均，数量差为 3.5 个。793 中改变数量的组也可改变位置，不能把组内净增全部归因于数量。

在四臂共同开隙的 229 个起点上，选址和数量对应中心绝对误差分别减少 0.00006758、0.00006466，区间均在零以上。但对应开隙数平均少 0.5 和 1.5 个，未通过完整判据。逐位置方法相对晶胞平均、固定数量后晶胞平均的误差改善区间均跨零。775 进一步检查共享比例。

[逐例](../../../runs/20261221/EXP-INV-772_202612211015/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-772_202612211015/verified.sha256)

[方案](../../../experiments/research/EXP-INV-772-新起点调频收益拆解.md) · [统计](../../../runs/20261221/EXP-INV-772_202612211015/metrics.json)
