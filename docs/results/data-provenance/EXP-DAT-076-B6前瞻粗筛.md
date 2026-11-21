---
title: EXP-DAT-076 B6 前瞻粗筛
summary: 比较新母体候选上模型与随机选样的81点 MPB 粗开隙。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-076
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 新母体候选上两组各64次查询的81点 MPB
dataset_scope: 256个新开发母体的 PWE 引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-076_202611212310
---

# EXP-DAT-076 B6 前瞻粗筛

在新母体的前瞻比较中，模型组和随机组各64个候选均有16个 B6–B7 粗开隙；粗覆盖0.67的数量分别为2个和1个。本批没有重现 EXP-DAT-075 回放中的开隙数量优势。[粗筛结果](../../../runs/20261121/EXP-DAT-076_202611212310/coarse_summary.json)

| 选样 | 查询 | 81点粗开隙 | 81点粗覆盖0.67 |
|---|---:|---:|---:|
| 随机 | 64 | 16 | 1 |
| 模型 | 64 | 16 | 2 |

两组重叠22个结构，查询并集106个均计算成功。256个候选在查询前经过近重复检查，13个与各自新母体相近并保留谱系；模型针对 B6 是否开隙训练，0.67覆盖是附加观察，不是模型学会指定频率的证据。[固定选样](../../../runs/20261121/EXP-DAT-076_202611212310/selection/selection.json) · [候选筛查](../../../runs/20261121/EXP-DAT-076_202611212310/child_near_summary.json)

两组粗开隙候选去重后25个，正在做密集采样与分辨率复核。以上结果为单个候选池和81点粗筛，密集复核后才能统计稳定开隙及可靠目标覆盖。
