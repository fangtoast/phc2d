---
title: EXP-INV-590 多峰设计的局部形状学习消融
summary: 五峰局部形状修正新增两个正宽、丢失一个，平均带宽改善区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-590
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 多峰设计的局部形状学习消融
dataset_scope: 584 同一开发组 97 个起点，等预算四种选址
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-590_202612202315
---

# 多峰设计的局部形状学习消融

单峰、五峰平均、双峰最小、五峰最小四种方法中，去掉形状修正的正宽数为 24、26、27、27，加回后为 24、25、29、28。仅五峰最小是预设主比较，新增两个正宽并丢失一个。

修正使五峰最小平均增宽 63.2，配对 95% 区间 [−2.7,142.4]，单位为归一化频率的百万分之一。五峰相对单峰增量在修正前后的差为 26.3，区间 [−62.6,118.1]。主比较未通过，不能将多峰收益直接归于局部形状学习。591 复查在预留组的效果。

[逐例](../../../runs/20261220/EXP-INV-590_202612202315/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-590_202612202315/verified.sha256)

[方案](../../../experiments/research/EXP-INV-590-多峰设计的局部形状学习消融.md) · [统计](../../../runs/20261220/EXP-INV-590_202612202315/metrics.json)
