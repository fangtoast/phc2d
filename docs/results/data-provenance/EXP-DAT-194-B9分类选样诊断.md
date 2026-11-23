---
title: EXP-DAT-194 B9分类选样诊断
summary: 两种直接分类器未改善B9粗开隙排序，目标频率粗覆盖未形成可靠命中。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-194
evidence_level: surrogate_held_out
evidence_date: 2026-11-23
evidence_scope: 三种子分类器对既有B9候选池的事后排序与查询诊断
dataset_scope: EXP-DAT-188开发数据及EXP-DAT-189的256个B9候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-194_202611232000
---

<!--
  Retrospective B9 classifier comparison.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-194 B9分类选样诊断

在既有 B9 候选池上，直接开隙分类没有改善排序：三个种子的81点粗开隙 ROC AUC 为 **0.524、0.509、0.551**，低于原带边回归模型的0.577、0.568、0.569。池中256个候选有74个粗开隙；该结果提示当前分类方案仍需改进，不能推断其他候选分布。[分类诊断](../../../runs/20261123/EXP-DAT-194_202611232000/ranking_diagnostic.json) · [原模型诊断](EXP-DAT-189-追加回灌前瞻粗筛.md)

| 方案 | 三个种子的粗开隙 AUC | 64次选样中的粗开隙数 | 64次选样中粗覆盖0.95数 |
|---|---|---|---|
| 直接开隙分类 | 0.524、0.509、0.551 | 21、23、19 | 1、0、0 |
| 直接0.95分类 | 0.499、0.516、0.530 | 16、19、20 | 1、1、1 |
| 共享随机组 | 不适用 | 16 | 0 |

两种分类模型使用 EXP-DAT-188 相同开发标签，各用三个训练种子及三成员集成。上表选样包含模型高分、分歧和随机探索，组间有重叠。整个候选池只有2个0.95粗覆盖候选，二者此前密集复核均未保留稳定带隙，因此上述粗覆盖不构成可靠命中；其他粗阴性并未全部密集复核。[前项密集复核](EXP-DAT-189-追加回灌前瞻粗筛.md) · [训练方案](../../../experiments/research/EXP-DAT-194-B9分类选样诊断.md)

该比较在候选池结果已知后提出，是事后诊断；分类分数不等于已校准的物理概率，固定0.95分类器也不证明连续调频或生成能力。需要新候选池上的冻结模型、等预算随机对照和独立 MPB 复核，才能判断下一轮选样收益。
