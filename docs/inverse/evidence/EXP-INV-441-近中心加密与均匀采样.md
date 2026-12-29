---
title: EXP-INV-441 近中心加密与均匀采样
summary: 等点数下近中心加密使平均宽度高估降低约 72%，两法均无假正宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-441
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 近中心加密与均匀采样
dataset_scope: 439 的 48 个等面积交换终点，全区 MPB 频谱回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-441_202612201300
---

# 近中心加密与均匀采样

两法各用 148 点。48 个交换终点中，近 Γ 加密把平均宽度高估从 0.000663 降至 0.000185。配对改善 0.000479，95% 区间 [0.000256, 0.000728]，18 例改善、28 例相同、2 例退步。两法均无假正宽，通过预定误差判据。

主要变化来自第三带漏峰，平均误差从 0.000633 降至 0.000177。第四带漏谷从 0.000031 降至 0.000008。这支持在这批交换终点上优先核查近中心区域。能否利用这一信息选到更好的修改位置，仍需比较不同选址方法生成的终点。

[逐例误差](../../../runs/20261220/EXP-INV-441_202612201300/new.csv) · [核验](../../../runs/20261220/EXP-INV-441_202612201300/verified.sha256)

[方案](../../../experiments/research/EXP-INV-441-近中心加密与均匀采样.md) · [统计](../../../runs/20261220/EXP-INV-441_202612201300/metrics.json)
