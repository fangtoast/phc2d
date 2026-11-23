---
title: EXP-DAT-119 B6扩充模型前瞻对照
summary: 在新候选池前瞻比较扩充标签带边模型与随机选样。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-119
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 三组各64次查询、并集165个粗算及7个目标粗覆盖候选密集复核
dataset_scope: 512个独立母体和双频PWE引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-119_202611220710
---

# EXP-DAT-119 B6扩充模型前瞻对照

在新母体池中，两个频率条件组与共享随机组各查询64个晶胞。对7个不同的目标粗覆盖候选密集复核后，0.65条件组确认2个可靠覆盖0.65，0.67条件组确认3个可靠覆盖0.67，随机组两个频率均未确认覆盖。[逐候选粗算](../../../runs/20261122/EXP-DAT-119_202611220710/coarse_summary.json) · [密集对照](../../../runs/20261122/EXP-DAT-119_202611220710/dense_comparison.json)

| 选样组 | 查询 | B6粗开隙 | 粗覆盖0.65 | 粗覆盖0.67 | 密集可靠覆盖自身目标 |
|---|---:|---:|---:|---:|---:|
| 0.65条件 | 64 | 13 | 2 | 1 | 2 |
| 0.67条件 | 64 | 17 | 1 | 5 | 3 |
| 随机 | 64 | 8 | 0 | 0 | 0 |

组间可以重叠，三组并集165个；模型、条件和名单在本池 MPB 标签产生前固定，512个后代与自身母体以外的参考近重复筛查无隔离对象。仅对目标粗覆盖并集做密集复核，其他候选在更密条件下可能发生带边变化，上表不代表全体64个候选的完整密集统计。该结果是单个物理引导候选池的小样本前瞻试点，不证明所有频率或几何分布稳定优于随机，也不是生成器筛选前命中率。[冻结选样](../../../runs/20261122/EXP-DAT-119_202611220710/selection/selection.json) · [实验方案](../../../experiments/research/EXP-DAT-119-B6扩充模型前瞻选样.md)
