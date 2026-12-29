---
title: EXP-INV-720 末轮组合排序的分辨率敏感性
summary: 固定 MPB 极值坐标提高分辨率后，末轮带宽均差仍为负。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-720
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 末轮组合排序的分辨率敏感性
dataset_scope: 681 共同有效 117 组。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-720_202612210735
---

# 末轮组合排序的分辨率敏感性

依次按有限元 192、MPB 128、160、192 比较。末轮相对十二点的均差为 6.85、−9.80、−9.09、−9.30，相对首轮为 4.99、−7.86、−7.02、−7.05，均以归一化频率百万分之一计。后两档使用 128 的极值坐标，未重新全区搜索。转共同坐标复查。

[逐例](../../../runs/20261221/EXP-INV-720_202612210735/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-720_202612210735/verified.sha256)

[方案](../../../experiments/research/EXP-INV-720-末轮组合排序的分辨率敏感性.md) · [统计](../../../runs/20261221/EXP-INV-720_202612210735/metrics.json)
