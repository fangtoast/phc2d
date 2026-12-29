---
title: EXP-INV-276 同量编辑轮廓核对
summary: 固定和重选方法在两种条件共 20 对分歧中，只有 1 对是相同轮廓的平移。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-276
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 同量编辑轮廓核对
dataset_scope: 274 冻结几何核对，无新增求解
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-276_202612192332
---

# 同量编辑轮廓核对

[274](EXP-INV-274-独立同量选址冻结.md) 按固定法限制增减量时，20 对同选、12 对轮廓不同。按重选法限制时，24 对同选、7 对轮廓不同，只有母系 27 的四像素移除是纯平移。两个条件共享 32 个起点，计数按条件分列。

即使允许旋转和镜像，19 对轮廓差别仍在。275 保留既定的等量策略比较。单独检验位置作用需要固定完整轮廓和增减方向。

[方案](../../../experiments/research/EXP-INV-276-同量编辑轮廓核对.md) · [分类](../../../runs/20261219/EXP-INV-276_202612192332/cases.csv) · [核验](../../../runs/20261219/EXP-INV-276_202612192332/verification.log)
