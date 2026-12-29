---
title: EXP-INV-063 B8 中心引导纯噪声配对试点
summary: 单种子中心引导改善多数可分辨裕量，但双频收益区间仍跨零。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-063
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 单训练种子、两目标各 64 张配对输出和两次 WSL 独立复核
dataset_scope: EXP-DAT-195/v51 开发集与七个认证子代母系
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-063_202612100622
---

<!--
  Record the paired center-guidance pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-063 B8 中心引导纯噪声配对试点

**单种子中心引导未通过双频调节小试门。** 0.76 与 0.80 分别确认命中 2/64、1/64，与同噪声宽度引导控制组的命中数相同；两个方向的保守 95% 配对命中收益区间均跨零，不进入该方法的三种子扩展。[冻结规格](../../../experiments/research/EXP-INV-063-B8中心引导纯噪声配对试点.md) · [逐晶胞交叉评分](../../../runs/20261210/EXP-INV-063_202612100622/cross_scored.csv)

| 输入目标 | 确认命中 / 未中 / 未判定 | 双频切换收益区间 | 相对控制组的收益区间 |
| --- | --- | --- | --- |
| 0.76 | 2 / 60 / 2 | [−0.1638, 0.1664] | [−0.1874, 0.1442] |
| 0.80 | 1 / 58 / 5 | [−0.1208, 0.2081] | [−0.2081, 0.1876] |

单张配对的物理裕量有变化：0.76 中 42 张改善、15 张变差，0.80 中 41 张改善、13 张变差；仅计两端通过数值门且变化超过不确定度之和的配对。0.76 的确认命中有一张获得、一张失去，0.80 的确认命中身份未变化。这些是同一开发批上的诊断，不能替代置信区间或独立种子检验。[逐配对诊断](../../../runs/20261210/EXP-INV-063_202612100622/paired_margin_diagnostic.json)

0.80 批次 53/64 张确认闭隙、7 张确认开隙、4 张未判定，提示闭隙是当前批次的重要瓶颈。两个目标各选一张通过数值门的代表在 WSL Ubuntu `meep_env` 独立复核，带边与远端一致；代表均未确认覆盖。复用控制组频谱并按哈希去重后新增 123 组频谱；远端预留 202.67 分配 CPU 小时，计入 WSL 与采样后实际约 63.76 分配 CPU 小时、0.183 GPU 卡时。[复核](../../../runs/20261210/EXP-INV-063_202612100622/wsl_crosscheck.json) · [成本](../../../runs/20261210/EXP-INV-063_202612100622/costs.json)

下一步针对八个已有近闭隙母本检查重复宽度引导的密集 MPB 效果；只有局部物理门通过，才设计新的纯噪声配对。[多步开隙诊断](../../../experiments/research/EXP-INV-064-B8近闭隙多步开隙诊断.md)
