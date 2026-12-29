---
title: EXP-INV-850 调频独立组竞争场提取
summary: 366 个起点中有 12 个第三带峰间距不超过 0.0005，第四带谷没有同等接近的竞争者。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-850
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 调频独立组竞争场提取
dataset_scope: 849 的全部原结构，每个提取五峰五谷的方向场。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-850_202612212151
---

# 调频独立组竞争场提取

在 192 有限元频率上比较前两个分离的候选峰、谷。128 有限元重新计算的 3660 份场能量归一最大偏差为 2.09×10⁻¹³。峰间距小提示修改后可能出现换位，仍须计算修改后的频谱。保留全部起点送入三任务推荐。

[逐例](../../../runs/20261221/EXP-INV-850_202612212151/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-850_202612212151/verified.sha256)

[方案](../../../experiments/research/EXP-INV-850-调频独立组竞争场提取.md) · [统计](../../../runs/20261221/EXP-INV-850_202612212151/metrics.json)
