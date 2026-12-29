---
title: EXP-INV-241 偏移修复全区验算
summary: 已知两个偏移点用于生成和评分后，母系 23 恢复 0.49 的全区保守覆盖，仅用于评分未确认覆盖。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-241
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 偏移修复全区验算
dataset_scope: 240 四组等查询预算推荐，三个不同结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-241_202612192130
---

# 偏移修复全区验算

母系 23 通过了针对已知失效位置的反馈修复。三个不同结构均通过采样与分辨率双门。只有将两个偏移点同时用于生成和评分的六点法通过名义和保守覆盖。该结构相对带隙为 4.11%，下带边转到 Γ，上带边位于约 (0.11265, −0.04882)。

| 方案 | 下带边 | 上带边 | 0.49 裕量 | 两误差之和 |
|---|---:|---:|---:|---:|
| 原四点延长、旋转对照 | 0.493723 | 0.501332 | −0.003723 | 0.000283 |
| 六点引导 | 0.488044 | 0.508506 | 0.001956 | 0.000083 |
| 仅六点评分 | 0.476304 | 0.489925 | −0.000075 | 0.000121 |

仅评分组名义未命中，但差距小于两误差之和。四点组的裕量高估了 0.005318。所有方法使用相同的新增 FEM 点数，偏移点由 227 全区诊断提供。后续需在看不到全区谱时确定测点。该开发例不计入独立成功率。

[方案](../../../experiments/research/EXP-INV-241-偏移修复全区验算.md) · [逐例](../../../runs/20261219/EXP-INV-241_202612192130/cases.csv) · [核验](../../../runs/20261219/EXP-INV-241_202612192130/verification.log)
