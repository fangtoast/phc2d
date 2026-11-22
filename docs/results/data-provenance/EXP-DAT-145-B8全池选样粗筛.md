---
title: EXP-DAT-145 B8全池选样粗筛
summary: 0.78条件组粗命中3个、随机组2个；0.84两组均为零。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-145
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: MPB前冻结三组选样，复用512候选81点粗算
dataset_scope: EXP-DAT-144开发侧独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-145_202611221130
---

# EXP-DAT-145 B8全池选样粗筛

全池 MPB 前冻结两个频率条件组及共用随机组各64个；复用 EXP-DAT-144 的512个粗算结果。0.78条件组有3个粗覆盖，随机组有2个；0.84条件组和随机组均为0。[冻结证据](../../../runs/20261122/EXP-DAT-145_202611221130/selection_frozen.json) · [粗筛对照](../../../runs/20261122/EXP-DAT-145_202611221130/coarse_comparison.json)

| 组别 | 查询 | 粗开隙 | 粗覆盖0.78 | 粗覆盖0.84 |
|---|---:|---:|---:|---:|
| 随机 | 64 | 25 | 2 | 0 |
| 0.78条件 | 64 | 16 | 3 | 0 |
| 0.84条件 | 64 | 18 | 1 | 0 |

所需密集复核正在进行；粗覆盖可能消失，稀疏的单池结果不足以证明稳定优势，也不是生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-145-B8全池前瞻选样对照.md)
