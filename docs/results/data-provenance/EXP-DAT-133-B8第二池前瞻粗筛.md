---
title: EXP-DAT-133 B8第二池前瞻粗筛
summary: 第二独立池密集复核确认两个目标条件组分别命中2个，随机组分别为1和0个。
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
evidence_scope: 两个条件组及共享随机组各64次81点MPB查询和7个粗覆盖候选密集复核
dataset_scope: 第二批512个B8物理引导候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-133_202611220930
---

# EXP-DAT-133 B8第二池前瞻粗筛

第二个独立候选池上，沿用冻结模型，在 MPB 查询前固定两个条件组与共享随机组各64个；三组去重后查询163个。任一目标粗覆盖的7个不同结构经密集复核，均保持开隙；0.80 条件组确认2个目标命中、随机组1个，0.84 条件组确认2个、随机组0个。[冻结选样](../../../runs/20261122/EXP-DAT-133_202611220930/selection/selection.json) · [密集复核](../../../runs/20261122/EXP-DAT-133_202611220930/dense_comparison.json)

| 组别 | 查询 | B8–B9 粗开隙 | 粗覆盖 0.80 | 粗覆盖 0.84 |
|---|---:|---:|---:|---:|
| 0.80 条件 | 64 | 26 | 2 | 4 |
| 0.84 条件 | 64 | 16 | 0 | 3 |
| 共用随机 | 64 | 15 | 1 | 0 |

112个后代与各自母体在既定阈值内相近并按规则保留，其余需要隔离的近重复匹配为零。两个独立池命中仍少，粗筛未覆盖者未全部密集复核；该结果不代表生成器筛选前命中率。[后代筛查](../../../runs/20261122/EXP-DAT-133_202611220930/child_near_summary.json) · [实验方案](../../../experiments/research/EXP-DAT-133-B8第二独立池前瞻对照.md)
