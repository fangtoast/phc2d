---
title: EXP-INV-065 B8 多步开隙与中心引导试点
summary: 多步引导增加确认开隙，但单种子双向命中收益区间均跨零。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-065
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 单训练种子、两目标各 64 张配对输出和两次 WSL 独立复核
dataset_scope: EXP-DAT-195/v51 开发集与七个认证子代母系
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-065_202612100904
---

<!--
  Record the repeated width and center guidance pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-065 B8 多步开隙与中心引导试点

**多步开隙与中心引导未通过单种子双向调频门。** 0.76 与 0.80 分别确认命中 2/64、3/64；0.80 比原同噪声控制组多两张确认解，但两个目标的保守 95% 配对收益区间均跨零，不能据此进入三种子扩展。[冻结规格](../../../experiments/research/EXP-INV-065-B8多步开隙与中心引导试点.md) · [逐候选交叉评分](../../../runs/20261210/EXP-INV-065_202612100904/cross_scored.csv)

| 输入目标 | 确认命中 / 未中 / 未判定 | 双频切换收益区间 | 相对原宽度引导控制组的收益区间 |
| --- | --- | --- | --- |
| 0.76 | 2 / 60 / 2 | [−0.2055, 0.1664] | [−0.1874, 0.1442] |
| 0.80 | 3 / 54 / 7 | [−0.1135, 0.2851] | [−0.2055, 0.2665] |

对同噪声的 [单步中心引导](EXP-INV-063-B8中心引导纯噪声配对试点.md)，0.80 有 52 张的带宽改善超过两端不确定度之和的两倍，9 张由确认闭隙转为确认开隙。该批共 15 张确认开隙，其中 3 张覆盖目标、8 张带隙整体低于目标、4 张高于目标；另有 40 张确认闭隙及 9 张开隙未判定。开隙改善尚未转化为可靠的目标切换。[方法间逐对诊断](../../../runs/20261210/EXP-INV-065_202612100904/paired_against_063.json)

每个目标各一张通过数值门的代表经 WSL Ubuntu `meep_env` 独立复核，带边与远端逐值一致；两张代表均确认闭隙和未覆盖。128 张新掩膜均进行密集重放，远端预留 202.67 分配 CPU 小时；计入 WSL 和采样后实际约 80.12 分配 CPU 小时、0.288 GPU 卡时。[独立复核](../../../runs/20261210/EXP-INV-065_202612100904/wsl_crosscheck.json) · [成本](../../../runs/20261210/EXP-INV-065_202612100904/costs.json)

下一步先复用已有配对频谱，检查目标两侧的带边偏差与代理中心偏差，区分无法开隙和开隙位置错误；再据此冻结新的单项干预。单种子开发结果不代表独立三种子交付，也不改变既有宽度引导的 B2/B3 回退结论。
