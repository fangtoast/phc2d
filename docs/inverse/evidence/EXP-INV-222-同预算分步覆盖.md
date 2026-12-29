---
title: EXP-INV-222 同预算分步覆盖
summary: 32 个开发母系中两种策略四点覆盖各 17 组，直接优化的四点平均得分更高，等待全区复算。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-222
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 同预算分步覆盖
dataset_scope: 216 的 32 个随机场母系，目标 0.44 与 0.49 各 16 组，FEM128 四点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-222_202612192019
---

# 同预算分步覆盖

**四步调中心再四步扩隙没有在四点得分上领先。** 两种新策略共同使用原结构场、每步更新的四点场和相同的候选构造规则，只有前四步的优化目标不同。每步比较单向增减介质以及等量交换，预测各点的频移后重新确定带边。候选最多改变 64 个边界像素。每条轨迹都从八个求解后的结构里选出一个。

| 策略 | 四点覆盖 / 32 | 平均覆盖相对带隙，未覆盖计零 | 八步求场累计秒 |
|---|---:|---:|---:|
| 直接优化覆盖 | 17 | 6.208% | 278.95 |
| 先调中心再优化覆盖 | 17 | 5.374% | 269.96 |
| 216 原调频轨迹按中心选步 | 16 | 2.496% | 238.72 |
| 同一原轨迹按覆盖选步 | 16 | 2.572% | 共用原轨迹 |

每种策略每个母系独立计费相当于 36 个 FEM128 波矢点，包括共用的起点四点。计时列只含八次场更新，不含初始场和候选构造。新旧轨迹的候选集也不同，不能将分数变化全部归因于评分规则。四点结果使用 216 的固定校准，属于开发诊断。

[223](../../../experiments/research/EXP-INV-223-同预算覆盖全区验证.md) 将按 217 的全区标准检查 65 个新结构，其他推荐复用已验掩膜，主要比较在每个母系上配对。以全区覆盖相对带隙和未决情况决定是否保留分步策略。

[方案](../../../experiments/research/EXP-INV-222-同预算分步覆盖.md) · [选择](../../../runs/20261219/EXP-INV-222_202612192019/choices.csv) · [冻结清单](../../../runs/20261219/EXP-INV-222_202612192019/tasks.json) · [核验](../../../runs/20261219/EXP-INV-222_202612192019/verification.log) · [轨迹归档](../../../runs/20261219/EXP-INV-222_202612192019/result.tgz)
