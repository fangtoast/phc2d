---
title: EXP-INV-059 B8 双频配对调节复验
summary: 两个目标均能三种子交付，但双向命中收益的保守区间均跨零。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-059
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 三训练种子、每目标每种子 64 张配对噪声输出及三个 WSL 独立复核
dataset_scope: EXP-DAT-195/v51 开发集与七个认证子代母系
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-059_202612100319
---

<!--
  Record the B8 paired frequency-control evaluation.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-059 B8 双频配对调节复验

**0.76 和 0.80 各自在三个种子的 64 张纯噪声批次中均有确认覆盖；但两个方向的保守 95% 配对命中收益区间在每个种子均跨零，尚未通过可靠调频门。** 两目标使用相同初始噪声和后验随机流，每条噪声每个输入交付一张晶胞。[冻结规格](../../../experiments/research/EXP-INV-059-B8双频配对调节复验.md) · [完整交叉评分](../../../runs/20261210/EXP-INV-059_202612100319/cross_scored.csv)

| 训练种子 | 0.76 确认命中 / 未中 / 未判定 | 0.80 确认命中 / 未中 / 未判定 | 0.76 收益区间 | 0.80 收益区间 |
| --- | --- | --- | --- | --- |
| 20262381 | 2 / 58 / 4 | 1 / 57 / 6 | [−0.2055, 0.2081] | [−0.1874, 0.2081] |
| 20262382 | 2 / 59 / 3 | 4 / 53 / 7 | [−0.2254, 0.1876] | [−0.1304, 0.3035] |
| 20262383 | 1 / 58 / 5 | 1 / 59 / 4 | [−0.2079, 0.2055] | [−0.1874, 0.1876] |

各目标的收益比较同一噪声下切换输入前后的目标覆盖，区间对未判定结果作保守处理。0.80 的输出及频谱复用 [EXP-INV-058](EXP-INV-058-B8末步引导三种子复验.md)，并逐值重放原始输出；0.76 的三个代表解分别为编号 38、13、46，均经 WSL Ubuntu `meep_env` 独立复核，带边与远端逐值一致。[逐批计数](../../../runs/20261210/EXP-INV-059_202612100319/by_seed.csv) · [独立复核](../../../runs/20261210/EXP-INV-059_202612100319/wsl_crosscheck.json)

另有回顾性中心方向信号：两种输入均确认开隙的 10 对晶胞，0.76 输入的真实带隙中心均更低；样本量小，不能替代命中收益的配对区间。[中心方向诊断](EXP-INV-061-B8双频代理中心方向诊断.md)

本轮新增 192 组远端密集频谱，远端预留 304 分配 CPU 小时；连同三个 WSL 复核及采样进程，实际约 121.18 分配 CPU 小时、0.369 GPU 卡时。[成本](../../../runs/20261210/EXP-INV-059_202612100319/costs.json)

下一步按冻结条件复验 B2–B3、B3–B4 的双向调频，并以正反边界扰动检验 B8 局部中心梯度。两项证据分别回答既有能力与新的调频干预是否可行，不改变本轮未通过的结论。[B2/B3 规格](../../../experiments/research/EXP-INV-060-B2与B3双向调频回退检验.md) · [B8 局部扰动规格](../../../experiments/research/EXP-INV-062-B8中心梯度正反扰动.md)
