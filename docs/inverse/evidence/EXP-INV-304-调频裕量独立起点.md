---
title: EXP-INV-304 调频裕量独立起点
summary: 65536 个新起点中 64 个通过四点初筛和排重，按预定顺序取前 32 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-304
evidence_level: physical_validation
evidence_date: 2026-12-20
evidence_scope: 调频裕量独立起点
dataset_scope: B3–B4 周期随机场四点 FEM 初筛
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-304_202612200150
---

# 调频裕量独立起点

65536 个周期随机场中，64 个在四点有限元初筛中有正带隙。对参考库与批内候选按平移、正方形对称变换和 2% 像素差排重后仍有 64 个。按种子顺序取前 32 个供调频与集中选址共同验证，两项实验共享样本。全区闭隙的起点仍纳入评价。

M9 用 192 核运行 151 秒。WSL 核验频率、顺序与排重通过。四点初筛不能确认全区开隙。

[方案](../../../experiments/research/EXP-INV-304-调频裕量独立起点.md) · [汇总](../../../runs/20261220/EXP-INV-304_202612200150/metrics.json) · [顺序](../../../runs/20261220/EXP-INV-304_202612200150/order.json)
