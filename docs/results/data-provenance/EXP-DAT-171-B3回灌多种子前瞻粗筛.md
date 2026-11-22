---
title: EXP-DAT-171 B3回灌多种子前瞻粗筛
summary: 独立候选池中旧模型、回灌模型和随机选样的粗筛及粗覆盖候选密集复核对照。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-171
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 13组各64次冻结查询，去重后268个候选的81点MPB粗筛与24个粗覆盖候选密集复核
dataset_scope: 独立周期场物理引导的B3开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-171_202611230400
---

# EXP-DAT-171 B3回灌多种子前瞻粗筛

在512个独立物理引导候选中，旧模型和回灌模型各三个匹配种子分别针对0.57、0.59各选64个，共享随机组选64个；所有名单先于 MPB 冻结，去重后268个候选完成81点粗算。任一目标粗覆盖的24个不同结构经 M9 密集复核，17个保持稳定开隙。[冻结选样](../../../runs/20261123/EXP-DAT-171_202611230400/selection/selection.json) · [逐候选粗算](../../../runs/20261123/EXP-DAT-171_202611230400/coarse_summary.json) · [密集复核](../../../runs/20261123/EXP-DAT-171_202611230400/dense_comparison.json)

| 目标频率 | 旧模型三个种子 | 回灌模型三个种子 | 共享随机 |
|---:|---:|---:|---:|
| 0.57 | 14/64、15/64、10/64 | 18/64、16/64、13/64 | 5/64 |
| 0.59 | 3/64、3/64、1/64 | 4/64、4/64、3/64 | 1/64 |

上表是粗覆盖数量。密集复核后，每组64次查询的已确认可靠命中如下：

| 目标频率 | 旧模型三个种子 | 回灌模型三个种子 | 共享随机 |
|---:|---:|---:|---:|
| 0.57 | 4、3、3 | 4、4、4 | 1 |
| 0.59 | 1、1、1 | 1、1、1 | 0 |

密集复核只覆盖任一目标的粗覆盖候选，未复核粗阴性可能另有可靠命中，表中数量因此是已确认下限；[EXP-DAT-174](../../../experiments/research/EXP-DAT-174-B3粗阴性密集抽查.md)正在抽查。组间选样重叠且共用候选池，不能将种子结果视为独立实验。结果来自候选池选样，不是生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-171-B3回灌多种子独立前瞻.md)
