---
title: EXP-INV-078 B8 输入条件偏移配对试点
summary: 输入偏移后 0.80 有确认解，但双向调频门未通过。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-11
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-078
evidence_level: solver_replay
evidence_date: 2026-12-11
evidence_scope: 一个训练种子、64 个同噪声配对及两张 M9 独立重放
dataset_scope: EXP-INV-072 的 20262383 采样批
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261211/EXP-INV-078_202612111230
---

<!--
  Record the B8 condition-offset paired pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-078 B8 输入条件偏移配对试点

**0.80 输入偏移后确认命中 13/64，对照为 9/64；双向调频保守 95% 区间下界均为负，未达到三种子复验进入门。** 同噪声 0.80 命中收益区间也跨零，不能确认偏移提高了交付率。[冻结规格](../../../experiments/research/EXP-INV-078-B8输入条件偏移配对试点.md) · [逐候选交叉评分](../../../runs/20261211/EXP-INV-078_202612111230/cross_scored.csv) · [完整结果](../../../runs/20261211/EXP-INV-078_202612111230/results.json)

| 比较 | 确认命中／未中／未判定 | 保守 95% 配对收益区间 |
| --- | --- | --- |
| 原 0.80 输入 | 9／42／13 | 对照 |
| 0.805 模型输入、0.80 目标引导 | 13／39／12 | 相对原输入 [−0.3254, 0.4083] |
| 调频至 0.76 | 复用原 0.76 输出 | [−0.2157, 0.4581] |
| 调频至 0.80 | 13／39／12 | [−0.1445, 0.5382] |

新输出中 21 张确认闭隙，17 张确认开隙但目标位于带隙上方；13 张确认解的几何指纹均不同。两目标共享同编号初始噪声与后验随机流，0.76 输出及原 0.80 对照频谱复用；新掩膜各提交一张，不筛选。本试验使用已见开发批次，不能估计独立新噪声表现，也不改写 EXP-INV-072 原结果。

两张代表在 M9 独立重放，带边最大差异为零。主求解与复核合计实际分配 42.49 CPU 小时、5090 采样计 0.304 GPU 卡时，低于 150 CPU 小时及 1 GPU 卡时预算。[复核](../../../runs/20261211/EXP-INV-078_202612111230/m9_independent_crosscheck.json) · [账目](../../../runs/20261211/EXP-INV-078_202612111230/costs.json) 下一步停止扩展该固定偏移，分析闭隙与偏频的共同成因，保留原三种子及 B2/B3 回退验收。有限波矢采样不构成连续布里渊区认证。
