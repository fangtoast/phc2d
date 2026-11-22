---
title: EXP-DAT-155 B3第二池前瞻粗筛
summary: 0.57条件组粗命中13个、随机组5个，0.59条件组6个、随机组0个。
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
evidence_scope: MPB前冻结三组选样，各64次查询及159个不同候选81点粗算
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

任一目标粗覆盖的21个不同晶胞正在密集波矢及空间分辨率复核，粗覆盖尚不能当作可靠命中。模型由既有开发诊断选定，结果受候选生成分布与单池样本限制，也不是生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-155-B3适配模型第二池对照.md)
