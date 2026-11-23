---
title: EXP-DAT-139 B9前瞻选样粗筛
summary: 0.86目标组确认一个可靠命中，0.90目标组候选未通过密集复核。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-139
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 163个候选81点MPB粗筛及两个粗覆盖候选密集复核
dataset_scope: B9–B10开发侧独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-139_202611221030
---

# EXP-DAT-139 B9前瞻选样粗筛

在 MPB 标签产生前，冻结模型对两个频率各选64个候选，另随机选64个；选样并集为163个不同结构，避免重复计算。[选样](../../../runs/20261122/EXP-DAT-139_202611221030/selection/selection.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-139_202611221030/coarse_summary.json)

| 组别 | 查询数 | 粗开隙 | 粗覆盖0.86 | 粗覆盖0.90 |
|---|---:|---:|---:|---:|
| 随机 | 64 | 14 | 0 | 0 |
| 0.86条件 | 64 | 15 | 1 | 0 |
| 0.90条件 | 64 | 15 | 0 | 1 |

两个粗覆盖候选完成密集复核：0.86条件组的1个候选可靠覆盖0.86，0.90条件组的候选未保持开隙；随机组没有粗覆盖候选进入复核。[密集复核](../../../runs/20261122/EXP-DAT-139_202611221030/dense_comparison.json)

单池命中稀少，未对粗筛未命中者全部密集复核，不足以证明稳定的选样优势；模型原先面向 B8 选样，本实验检验跨带对应用，不是生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-139-B9前瞻选样对照.md)
