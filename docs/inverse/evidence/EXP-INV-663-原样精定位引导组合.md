---
title: EXP-INV-663 原样精定位引导组合
summary: 原样独自精定位峰谷后五组改变选择，两例已知退步均保留原决策。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-663
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 原样精定位引导组合
dataset_scope: 87 组开发起点，补测原样独自搜索的两个极值位置。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-663_202612210511
---

# 原样精定位引导组合

在 12 点基础上只补第三带峰，3 组改变选择。只补第四带谷，2 组改变。两者都补时 5 组改变，无一选择保留原样。311359 的两对换位也保持不变。

402834 和 441348 的原样独自搜索均落在 (0, −0.5) 的第三带峰和 (−0.5, −0.5) 的第四带谷，这两个点已在原 12 点内。两例补点后预测增益仍分别为 +505 和 +305 个归一化频率百万分之一。659 的共同补点包含其他终点找到的更高峰。下一步在原样上为远离高对称点的候选峰保留单独的搜索窗口。664 另核验本轮五个改变选择的起点。

[锁定选择](../../../runs/20261221/EXP-INV-663_202612210511/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-663_202612210511/verified.sha256)

[方案](../../../experiments/research/EXP-INV-663-原样精定位引导组合.md) · [统计](../../../runs/20261221/EXP-INV-663_202612210511/metrics.json)
