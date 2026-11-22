---
title: EXP-DAT-160 B3回灌模型前瞻粗筛
summary: 新候选池中两模型粗覆盖高于随机，密集复核进行中。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-160
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: MPB前冻结五组选样，各64次查询及210个不同候选81点粗算
dataset_scope: 独立周期场母体的B3物理引导开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-160_202611221400
---

# EXP-DAT-160 B3回灌模型前瞻粗筛

在新的512候选池、每组64次预冻结查询下，0.57条件的原模型、回灌模型与共享随机组分别有11、12、2个粗覆盖；0.59条件分别为9、9、1个。五组选样存在重叠，去重后共210个不同晶胞接受81点 MPB。[冻结选样](../../../runs/20261122/EXP-DAT-160_202611221400/selection/selection.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-160_202611221400/coarse_summary.json)

| 查询组 | 查询数 | B3–B4 粗开隙 | 粗覆盖0.57 | 粗覆盖0.59 |
|---|---:|---:|---:|---:|
| 原模型，0.57 | 64 | 30 | 11 | 3 |
| 原模型，0.59 | 64 | 18 | 2 | 9 |
| 回灌模型，0.57 | 64 | 28 | 12 | 3 |
| 回灌模型，0.59 | 64 | 20 | 2 | 9 |
| 共享随机 | 64 | 5 | 2 | 1 |

任一目标粗覆盖的27个不同晶胞正在密集复核；上表不能当成可靠物理命中率。单个独立候选池和单一固定种子不足以证明回灌稳定改善主动学习，也不是生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-160-B3回灌模型前瞻对照.md)
