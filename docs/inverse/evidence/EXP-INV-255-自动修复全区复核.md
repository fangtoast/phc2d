---
title: EXP-INV-255 自动修复全区复核
summary: 母系 23 的两轮与四轮追踪都恢复 0.49 覆盖，均匀和单轮方案未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-255
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 自动修复全区复核
dataset_scope: 253 冻结的母系 23 四个修复推荐
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-255_202612192219
---

# 自动修复全区复核

四个结构都通过全区采样和分辨率检查。两轮与四轮追踪的实际裕量分别为 0.000561、0.000360，均超过两项误差之和。均匀和单轮自适应的裕量为 −0.004185、−0.001586，稀疏预测的覆盖均未复现。

[241](EXP-INV-241-偏移修复全区验算.md)中，四点延长的裕量为 −0.003723，事先知道偏移位置的六点引导为 0.001956。自动追踪在这个开发例中恢复了覆盖，余量比已知位置引导小。仍需检验新母系，四个推荐不能当作四个独立任务。

[方案](../../../experiments/research/EXP-INV-255-自动修复全区复核.md) · [逐例](../../../runs/20261219/EXP-INV-255_202612192219/cases.csv) · [核验](../../../runs/20261219/EXP-INV-255_202612192219/verification.log)
