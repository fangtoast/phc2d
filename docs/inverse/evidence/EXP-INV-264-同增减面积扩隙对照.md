---
title: EXP-INV-264 同增减面积扩隙对照
summary: 两种等量条件下，重选带边在出现分歧的母系中均提高有符号带宽，超过保守误差界的分别有三组和两组。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-264
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 同增减面积扩隙对照
dataset_scope: 242 的 16 个母系，复用 243 并补算 3 个结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-264_202612192242
---

# 同增减面积扩隙对照

每个条件下均有 16 组通过双门。两种方法在各自条件下增加和移除的像素数分别一致。表中为重选减固定，均值含同选的零差。

| 按哪种推荐限定增减量 | 同选 | 分歧 | 带宽增加 | 超过保守误差界 | 平均带宽差 | 平均相对带隙差 |
|---|---:|---:|---:|---:|---:|---:|
| 固定 | 11 | 5 | 5 | 3 | 0.001393 | 0.000673 |
| 重选 | 13 | 3 | 3 | 2 | 0.001102 | 0.002009 |

固定量条件下，34、39、40 超过保守界。40 贡献最大，但两项都闭隙，相对带隙差为零。按重选量限定时，40 和 46 超过保守界，46 贡献了大部分增量。38 在两种条件下重复了同一对编辑。两个条件共涉及五个有分歧的母系，不能叠加计数。

等量时仍有改善，说明仅凭增减数量无法解释全部差异。编辑位置和局部形状仍会同时变化。这里是[263](EXP-INV-263-预留母系带边竞争分解.md)后的追查，需在新母系冻结同量比较，分别检验开隙与带宽变化。

[方案](../../../experiments/research/EXP-INV-264-同增减面积扩隙对照.md) · [选择](../../../runs/20261219/EXP-INV-264_202612192242/choices.csv) · [配对](../../../runs/20261219/EXP-INV-264_202612192242/cases.csv) · [统计](../../../runs/20261219/EXP-INV-264_202612192242/metrics.json) · [核验](../../../runs/20261219/EXP-INV-264_202612192242/verification.log)
