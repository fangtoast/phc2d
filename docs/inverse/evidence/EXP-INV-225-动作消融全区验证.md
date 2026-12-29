---
title: EXP-INV-225 动作消融全区验证
summary: 全区复核支持等面积交换与两带场差排序的贡献，预测时重选带边相对固定位置的优势未确立。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-225
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 动作消融全区验证
dataset_scope: 32 个开发母系，直接覆盖八步，160 条冻结推荐，新增 79 个加密 MPB 结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-225_202612192029
---

# 动作消融全区验证

在相同的八步搜索预算下，保留等面积交换、上下两带场差排序。禁用其中任一项都会降低覆盖得分。固定修改前的极值位置用于预测排名时，尚未确认平均损失。固定位置策略仍在每步实算后按四点重选带边。

| 去掉的能力 | 共同可判 | 完整法胜 / 平 / 负 | 完整法减对照的平均得分及同时区间 |
|---|---:|---:|---:|
| 等面积交换 | 31 | 17 / 14 / 0 | 0.01379 [0.00428, 0.02983] |
| 两带场差排序 | 30 | 16 / 14 / 0 | 0.01335 [0.00579, 0.02500] |
| 两项都去掉 | 31 | 17 / 14 / 0 | 0.02759 [0.01279, 0.04661] |
| 预测时重选极值 | 31 | 4 / 16 / 11 | 0.00011 [−0.00304, 0.00500] |

名义覆盖下两项贡献的交互为 0.00047，同时区间为 −0.01442 至 0.01614，不能据此认定二者相互增强。按误差收紧覆盖条件后，五项比较结论保持。完整法与禁用交换在母系 23 未决，去掉场差排序在母系 31 未决，均按比较分别排除。

完整法确认覆盖 17 组，两项都去掉时名义覆盖 15 组、保守覆盖 14 组。此结果支持在后续完整搜索中保留两种动作生成方式，能否靠更多步数扩大覆盖由 227 判断。

[方案](../../../experiments/research/EXP-INV-225-动作消融全区验证.md) · [逐例](../../../runs/20261219/EXP-INV-225_202612192029/cases.csv) · [统计](../../../runs/20261219/EXP-INV-225_202612192029/metrics.json) · [汇总复核](../../../runs/20261219/EXP-INV-225_202612192029/compare.log) · [频谱核验](../../../runs/20261219/EXP-INV-225_202612192029/verification.log)
