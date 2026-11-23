---
title: EXP-DAT-186 B9二值投影配对对照
summary: 同母体比较中直通估计改变结构更多，但两个目标均无81点粗覆盖。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-186
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 开发母体配对生成与81点十带MPB粗筛
dataset_scope: B9两个目标各128个母体的配对候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-186_202611231200
---

<!--
  Paired projection comparison for B9 candidate generation.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-186 B9二值投影配对对照

相同母结构和目标下，直通估计产生了更大的像素变化，但没有提高目标频率粗覆盖：0.82 和 0.95 各128对候选，两种方法在各自目标上均为 **0 / 128**。这次对照不能支持用直通估计解决 B9 目标搜索的结论。[冻结配对与粗筛结果](../../../runs/20261123/EXP-DAT-186_202611231200/comparison/coarse_comparison.json)

| B9目标频率 | 软投影粗开隙 / 128 | 直通估计粗开隙 / 128 | 两种方法各自的目标粗覆盖 / 128 |
|---|---:|---:|---:|
| 0.82 | 24 | 0 | 0、0 |
| 0.95 | 32 | 5 | 0、0 |

粗开隙仅表示81个采样点上带隙为正，并不意味着包含目标频率，也尚未经密集复核。每个目标使用128个开发母体，各自生成两种候选；同母体的两组各有一对完全相同，故共计510个唯一候选进行 MPB 计算。全部256个配对均保留。[实验方案](../../../experiments/research/EXP-DAT-186-B9二值投影配对对照.md) · [原始计算结果](../../../runs/20261123/EXP-DAT-186_202611231200/coarse_summary.json)

以对齐像素比较，软投影候选分别有114、83个与母体相差不超过1%，直通估计均为7个；直通估计的变化率中位数分别约为65.1%、53.9%。该比较未最小化周期平移或对称操作，只反映生成变化，不代表物理性能或结构多样性合格。[形状变化诊断](../../../runs/20261123/EXP-DAT-186_202611231200/binary_change_diagnostic.json)

本次没有目标粗覆盖对象可供按预定流程密集复核；粗阴性并未逐个密集复算，且只测试了这批开发母体与两种方法。结果不证明目标频率不可实现。下一步应探索不同结构提案或优化策略，同时保留同预算随机对照和真实 MPB 复核。

后续事后复核其他频率粗开隙发现：一个原针对0.95生成的候选可靠覆盖0.82，另一个原针对0.82生成的候选可靠覆盖0.95；不改变本实验原目标配对粗覆盖为零的结果。[跨频复核](EXP-DAT-187-B9跨频库存复核.md)
