---
title: EXP-DAT-121 B9物理引导配对诊断
summary: 截断3软前向略增粗开隙，二值前向未改善目标覆盖。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-121
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 两个目标各32个母体、三种配对设置的81点MPB
dataset_scope: EXP-DAT-120开发侧两个预定母体分片
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-121_202611220730
---

# EXP-DAT-121 B9物理引导配对诊断

在每个目标频率的同一32个母体上，截断3软前向相对截断2软前向得到略多的 MPB 粗开隙；截断3二值前向虽然改变了所有硬掩膜，粗开隙却更少。三种设置在两个目标上均未找到粗覆盖。[逐组与配对统计](../../../runs/20261122/EXP-DAT-121_202611220730/comparison.json)

| 目标 | 截断及前向 | 未改变的掩膜 | B9粗开隙 | 粗覆盖目标 |
|---|---|---:|---:|---:|
| 0.78 | 截断2、软前向 | 15 | 3 | 0 |
| 0.78 | 截断3、软前向 | 9 | 4 | 0 |
| 0.78 | 截断3、二值前向 | 0 | 1 | 0 |
| 0.88 | 截断2、软前向 | 26 | 6 | 0 |
| 0.88 | 截断3、软前向 | 17 | 9 | 0 |
| 0.88 | 截断3、二值前向 | 0 | 0 | 0 |

实验复用 EXP-DAT-120 的基线标签，并对去重后的103个新掩膜做同配置81点 MPB；直通梯度只是近似。增加形状变化不等于改善物理目标；这两个开发母体分片不足以确定失败原因，也不能断言目标频率不可实现。应继续探索其他几何提案、目标频率和引导设置，并以独立母体、实际 MPB及密集复核检验。[去重映射](../../../runs/20261122/EXP-DAT-121_202611220730/mapping.json) · [实验方案](../../../experiments/research/EXP-DAT-121-B9物理引导配对诊断.md)
