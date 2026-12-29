---
title: EXP-INV-866 从闭隙预警到调频回退
summary: 247 个四点开隙起点中，原场能量差回退保回全部 12 个带隙，调准数仍为 50。相对中位数未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-866
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 从闭隙预警到调频回退
dataset_scope: 855 开发组每个起点先固定一条路径，取得一次四点实算带边，113 个四点闭隙起点不追加。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-866_202612212333
---

# 从闭隙预警到调频回退

只看预计中心改善会继续 208 次，留下 235 个带隙、50 次调准。按开发组留组中位数、原场能量差和方向模型判断，分别留下 245、247、246 个带隙，调准 49、50、50 次。相对只看中心的开隙率增量，能量差和方向模型的校正区间分别为 1.75 至 8.73、1.50 至 8.40 个百分点。两者相对中位数均未通过。

能量差预警使 13 次追加回退，其中 12 次保回带隙，另 1 次放弃了未达标的调频改善。与只看中心相比，235 个共同开隙起点的平均中心绝对误差增加 0.000016。完全依赖预测的方向法仅保有 244 个带隙和 48 次调准。下一步在新起点和不同锚点复核。

[逐例](../../../runs/20261221/EXP-INV-866_202612212333/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-866_202612212333/verified.sha256)

[方案](../../../experiments/research/EXP-INV-866-从闭隙预警到调频回退.md) · [统计](../../../runs/20261221/EXP-INV-866_202612212333/metrics.json)
