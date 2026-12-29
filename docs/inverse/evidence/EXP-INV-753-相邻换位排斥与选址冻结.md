---
title: EXP-INV-753 相邻换位排斥与选址冻结
summary: 在交互法指定的换位次数下，优先减少共边使推荐一致数由 74 增至 93。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-753
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 相邻换位排斥与选址冻结
dataset_scope: 沿用 679 的 120 个起点，按 702 的 14 点预测筛选。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-753_202612210911
---

# 相邻换位排斥与选址冻结

原线性与交互法一致 62 例。只禁止新增共边、只禁止移除共边、同时禁止两类时，一致数分别为 55、36、31。主例 214001576863 中同时禁止两类共边可复现交互法的四组换位，不能据此推广至全部起点。

固定交互法建议的次数后，最少共边规则改变 45 个选择，24 个转向交互法，5 个偏离。主例的同次数线性方案有一条新增和两条移除共边，交互法与最少共边方案均为零。该对照使用了交互法提供的次数。754 按真实频宽评估，并单独处理三种不借用次数的规则。

[逐例](../../../runs/20261221/EXP-INV-753_202612210911/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-753_202612210911/verified.sha256)

[方案](../../../experiments/research/EXP-INV-753-相邻换位排斥与选址冻结.md) · [统计](../../../runs/20261221/EXP-INV-753_202612210911/metrics.json)
