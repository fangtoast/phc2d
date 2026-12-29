---
title: EXP-INV-865 场能量失衡与闭隙独立检验
summary: 新组 29 条闭隙路径均在固定原峰谷时闭合，原场能量差可预警其中 26 条。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-865
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 场能量失衡与闭隙独立检验
dataset_scope: 854 的 1464 条四点至二十四点路径，增加及移除各 732 条
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-865_202612212327
---

# 场能量失衡与闭隙独立检验

增加介质时 449 条起初开隙，24 条闭合，来自 13 个起点。移除时 442 条起初开隙，5 条闭合，来自 3 个起点。固定四点修改时的峰谷位置已能复现所有闭合，重选和细化未新增闭合。

给定四点实算带宽，原场能量差分别检出 23、3 条，误报 0、3 条。方向模型检出 20、5 条，误报 0、3 条。两种预测在增减两侧的带宽变化平均绝对误差均优于开发组中位数，四项均通过。是否能保住更多带隙另见 867。

[逐例](../../../runs/20261221/EXP-INV-865_202612212327/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-865_202612212327/verified.sha256)

[方案](../../../experiments/research/EXP-INV-865-场能量失衡与闭隙独立检验.md) · [统计](../../../runs/20261221/EXP-INV-865_202612212327/metrics.json)
