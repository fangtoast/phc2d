---
title: EXP-DAT-133 B8第二池前瞻粗筛
summary: 第二独立池的两个B8频率条件组选样粗覆盖多于随机组，密集复核进行中。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-133
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 两个条件组及共享随机组各64次81点MPB查询
dataset_scope: 第二批512个B8物理引导候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-133_202611220930
---

# EXP-DAT-133 B8第二池前瞻粗筛

第二个独立候选池上，沿用冻结模型，在 MPB 查询前固定两个条件组与共享随机组各64个；三组去重后查询163个。0.80 条件组有2个粗覆盖、随机组1个；0.84 条件组有3个粗覆盖、随机组0个。任一目标粗覆盖的7个不同结构正在密集复核。[冻结选样](../../../runs/20261122/EXP-DAT-133_202611220930/selection/selection.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-133_202611220930/coarse_summary.json)

| 组别 | 查询 | B8–B9 粗开隙 | 粗覆盖 0.80 | 粗覆盖 0.84 |
|---|---:|---:|---:|---:|
| 0.80 条件 | 64 | 26 | 2 | 4 |
| 0.84 条件 | 64 | 16 | 0 | 3 |
| 共用随机 | 64 | 15 | 1 | 0 |

112个后代与各自母体在既定阈值内相近并按规则保留，其余需要隔离的近重复匹配为零。81点粗覆盖可能在密集复核中消失；该结果不代表生成器筛选前命中率。[后代筛查](../../../runs/20261122/EXP-DAT-133_202611220930/child_near_summary.json) · [实验方案](../../../experiments/research/EXP-DAT-133-B8第二独立池前瞻对照.md)
