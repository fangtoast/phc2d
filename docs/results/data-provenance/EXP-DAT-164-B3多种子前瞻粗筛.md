---
title: EXP-DAT-164 B3多种子前瞻粗筛
summary: 新池两组匹配种子的目标粗覆盖完成，密集复核进行中。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-164
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 九组各64次冻结查询及245个不同候选81点粗算
dataset_scope: 独立周期场母体的B3物理引导开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-164_202611221440
---

# EXP-DAT-164 B3多种子前瞻粗筛

在新的512候选池中，两个匹配训练种子的原模型、回灌模型与共享随机各按目标选64个；九组选样重叠，去重后245个晶胞完成81点 MPB。表中每个数是对应目标查询组的粗覆盖数。[冻结选样](../../../runs/20261122/EXP-DAT-164_202611221440/selection/selection.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-164_202611221440/coarse_summary.json)

| 目标频率 | 原模型种子812 | 回灌模型种子812 | 原模型种子813 | 回灌模型种子813 | 共享随机 |
|---:|---:|---:|---:|---:|---:|
| 0.57 | 12/64 | 14/64 | 8/64 | 12/64 | 4/64 |
| 0.59 | 6/64 | 6/64 | 5/64 | 5/64 | 0/64 |

表中是81点粗覆盖，不等于可靠物理命中；任一目标粗覆盖的31个不同晶胞正在密集复核。两个种子共用同一个候选池和随机组，组间结果不能相加为独立实验，也不是生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-164-B3多种子前瞻复验.md)
