---
title: EXP-DAT-146 B3前瞻选样粗筛
summary: 0.57条件组粗命中4个、随机组5个；0.59条件组0个、随机组3个。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-146
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: MPB前冻结三组选样，各64次查询及155个不同候选81点粗算
dataset_scope: 独立随机场母体的B3物理引导开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-146_202611221140
---

# EXP-DAT-146 B3前瞻选样粗筛

固定带边模型在本池中未超过随机选样：0.57条件组粗覆盖4个、随机组5个；0.59条件组粗覆盖0个、随机组3个。两条件组及共享随机组各选64个，重叠去重后实际求解155个不同晶胞。选样名单在本池 MPB 标签产生前固定。[冻结选样](../../../runs/20261122/EXP-DAT-146_202611221140/selection/selection.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-146_202611221140/coarse_summary.json)

| 选样组 | 查询 | B3–B4 粗开隙 | 粗覆盖0.57 | 粗覆盖0.59 |
|---|---:|---:|---:|---:|
| 随机 | 64 | 16 | 5 | 3 |
| 0.57条件 | 64 | 8 | 4 | 0 |
| 0.59条件 | 64 | 5 | 1 | 0 |

任一目标粗覆盖的12个不同结构正在做密集波矢及空间分辨率复核；粗覆盖不能直接当作可靠命中。候选来自两个目标的物理引导分布，这个单池结果不证明其他候选分布下的模型表现，也不是生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-146-B3前瞻选样对照.md)
