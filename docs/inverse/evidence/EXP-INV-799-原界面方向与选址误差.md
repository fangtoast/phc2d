---
title: EXP-INV-799 原界面方向与选址误差
summary: 原界面方向在四组带边误差比较中改善三组，九项选址比较均未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-799
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 原界面方向与选址误差
dataset_scope: 旧组 384 起点训练，新噪声 336 起点事后回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-799_202612211235
---

# 原界面方向与选址误差

相对已含原场能和异相邻边数的修正，增加介质时第三、四带平均绝对误差从 108.05、53.79 降至 101.75、49.16。移除时第四带从 47.89 降至 47.05，第三带从 73.14 升至 73.99，后者差异区间跨零。单位为归一化频率的百万分之一。

四种方法均开隙 218 个、调准 32 个、覆盖 137 个。39 和 154 的覆盖推荐均未改变。暂不替换方向模型，转查原命中保护。

[逐例](../../../runs/20261221/EXP-INV-799_202612211235/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-799_202612211235/verified.sha256)

[方案](../../../experiments/research/EXP-INV-799-原界面方向与选址误差.md) · [统计](../../../runs/20261221/EXP-INV-799_202612211235/metrics.json)
