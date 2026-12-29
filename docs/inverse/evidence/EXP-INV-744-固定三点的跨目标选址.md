---
title: EXP-INV-744 固定三点的跨目标选址
summary: 共享斜率相对界面和原场能降低中心频移误差，并降低七选一的调频误差，达标数不变。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-744
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 固定三点的跨目标选址
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，384 个已见生成起点，原样五峰五谷的有限元回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-744_202612210833
---

# 固定三点的跨目标选址

原场能、界面、共享斜率、分开斜率的中心频移平均绝对误差依次为 175.32、129.81、86.97、88.73 个归一化频率百万分之一。共享斜率对前两法均改善，分开斜率没有进一步改善。

等界面二选一的三项比较均未通过，四法均达标 24 次。七选一时共享斜率相对界面与原场能的中心误差降幅分别为 14.85 与 13.72，均通过。四法均开隙 265 个，达到全部 27 个可达调频目标。需增加可达候选才能验证达标增量。

[逐例](../../../runs/20261221/EXP-INV-744_202612210833/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-744_202612210833/verified.sha256)

[方案](../../../experiments/research/EXP-INV-744-固定三点的跨目标选址.md) · [统计](../../../runs/20261221/EXP-INV-744_202612210833/metrics.json)
