---
title: EXP-DAT-159 B3前瞻标签回灌训练
summary: 回灌326个已查询标签后，目标前20命中未变，带边误差与开隙检出随种子变化。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-159
evidence_level: surrogate_held_out
evidence_date: 2026-11-22
evidence_scope: 三个匹配种子模型在原102个留出母系上的81点带边诊断
dataset_scope: EXP-DAT-149开发数据及EXP-DAT-151和155已查询开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-159_202611221350
---

# EXP-DAT-159 B3前瞻标签回灌训练

向原训练数据加入两轮前瞻查询的326个不同开发晶胞后，三个种子在原102个留出晶胞上按目标裕量各取前20个，0.57和0.59的81点粗覆盖命中仍均为4个，与未回灌模型相同。带边误差及开隙分类表现并非各种子一致改善。[逐种子比较](../../../runs/20261122/EXP-DAT-159_202611221350/comparison.json) · [训练数据来源](../../../runs/20261122/EXP-DAT-159_202611221350/split_summary.json)

| 指标 | 未回灌，三个种子 | 回灌326例，三个种子 |
|---|---|---|
| 上带边平均绝对误差 | 0.00735、0.00661、0.00570 | 0.00546、0.00636、0.00814 |
| 20个粗开隙中的检出数 | 6、8、11 | 11、9、8 |
| 粗开隙误报数 | 6、7、23 | 17、13、8 |
| 0.57 前20粗覆盖 | 4、4、4 | 4、4、4 |
| 0.59 前20粗覆盖 | 4、4、4 | 4、4、4 |

这两轮新增数据的选样包含模型和随机候选，且上述留出集已在此前诊断中使用；结果说明本次回灌尚未在该留出集显示目标排序收益，不能推出新候选上的主动学习效果。新旧模型在新的独立候选池、固定查询预算及 MPB 复核下仍需比较，也不能把这些数值当作生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-159-B3前瞻标签回灌训练.md)
