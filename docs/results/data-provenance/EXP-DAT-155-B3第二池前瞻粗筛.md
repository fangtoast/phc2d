---
title: EXP-DAT-155 B3第二池前瞻粗筛
summary: 精细复核后，0.57条件组与随机组均为2/64，0.59条件组与随机组均为0/64。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-155
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: MPB前冻结三组各64次查询、159个不同候选81点粗算及21个粗命中密集复核
dataset_scope: 第二批独立随机场母体的B3物理引导开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-155_202611221310
---

# EXP-DAT-155 B3第二池前瞻粗筛

同一固定模型在第二个独立候选池粗筛中，0.57条件组确认13个粗覆盖、随机组5个；0.59条件组6个、随机组0个。两条件组与共享随机组各选64个，去重后查询159个不同晶胞，名单在本池 MPB 标签产生前冻结。[冻结选样](../../../runs/20261122/EXP-DAT-155_202611221310/selection/selection.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-155_202611221310/coarse_summary.json)

| 选样组 | 查询 | B3–B4 粗开隙 | 粗覆盖0.57 | 粗覆盖0.59 |
|---|---:|---:|---:|---:|
| 随机 | 64 | 9 | 5 | 0 |
| 0.57条件 | 64 | 21 | 13 | 4 |
| 0.59条件 | 64 | 15 | 2 | 6 |

任一目标粗覆盖的21个不同晶胞完成密集波矢及空间分辨率复核，其中14个仍有稳定开隙。按各组原始64次查询计，0.57条件组与随机组分别为 **2/64、2/64**；0.59条件组与随机组均为 **0/64**。0.57 条件组与随机组的两个可靠命中实际上是同两种结构；各组有重叠，不能把命中直接相加。[精细复核结果](../../../runs/20261122/EXP-DAT-155_202611221310/dense_comparison.json)

本池的粗筛优势未转化为可靠目标命中优势。只有任一目标粗覆盖者被密集复核，因此这是预定两阶段查询流程下的结果；粗筛阴性并未接受相同密集复核。模型由既有开发诊断选定，结果受候选生成分布与单池样本限制，也不是生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-155-B3适配模型第二池对照.md)
