---
title: EXP-DAT-175 B3高频冻结粗筛
summary: 512个冻结评估候选完成粗筛，25个目标粗覆盖结构密集复核后确认4个可靠目标覆盖。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-175
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 512个冻结候选之81点十带MPB粗筛及25个目标粗覆盖候选的密集复核
dataset_scope: B3验证及测试侧独立周期场候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-175_202611230420
---

<!--
  Frozen B3 high-frequency evaluation coarse screening.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-175 B3高频冻结粗筛

验证和测试各256个独立母体在求解前冻结，各自128个针对0.57、128个针对0.59生成候选；512个母体和512个后代均通过本批1%周期对称近重复检查。81点十带 MPB 粗筛得到以下覆盖数量。[母体检查](../../../runs/20261123/EXP-DAT-175_202611230420/parent_near_summary.json) · [后代检查](../../../runs/20261123/EXP-DAT-175_202611230420/child_near_summary.json) · [目标选样](../../../runs/20261123/EXP-DAT-175_202611230420/refine_inputs/manifest.json)

| 划分 | 0.57粗覆盖 / 128 | 0.59粗覆盖 / 128 |
|---|---:|---:|
| 验证 | 8 | 5 |
| 测试 | 6 | 6 |

25个粗覆盖对象完成密集波矢和分辨率复核。验证侧0.57、0.59分别有 **1、1个**可靠目标覆盖；测试侧分别有 **2、0个**。四组稳定开隙分别为8、3、5、2个，共18个晶胞。[逐组密集复核](../../../runs/20261123/EXP-DAT-175_202611230420/dense_comparison.json)

16个粗筛分片最多8个并发、各32 CPU，从首分片开始到末分片结束约118秒，约260个候选/分钟；不含排队、查重、传输及密集复核。该批用于构建冻结评估数据，不能解释为条件生成器的命中率。[逐候选粗算](../../../runs/20261123/EXP-DAT-175_202611230420/results.json) · [实验方案](../../../experiments/research/EXP-DAT-175-B3高频冻结评估补样.md)
