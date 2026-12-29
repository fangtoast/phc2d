---
title: EXP-INV-070 B8 直接裕量成对诊断
summary: 直接裕量引导达到局部配对门，纯噪声双向调频仍待验证。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-070
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 八个宽度引导输出与中心引导逐对比较及两张 M9 独立重放
dataset_scope: EXP-INV-068 的 9×9 引导输出
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-070_202612101854
---

<!--
  Record paired direct-margin guidance diagnosis.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-070 B8 直接裕量成对诊断

**直接裕量引导达到预设局部门：8 对中 4 对的目标裕量可分辨提升，中心引导的 2 个确认解均保留。** 其中编号 5 从确认未中变为确认覆盖 0.80；编号 49 的确认解仍覆盖，编号 44 的掩膜未变化。局部扰动不计作纯噪声交付。[冻结规格](../../../experiments/research/EXP-INV-070-B8直接裕量成对诊断.md) · [逐对结果](../../../runs/20261210/EXP-INV-070_202612101854/results.json)

| 编号 | 变化像素 | 相对中心引导的裕量变化 | 输出判断 |
| --- | ---: | ---: | --- |
| 5 | 16 | +0.003045 | 确认覆盖，改善可分辨 |
| 49 | 8 | +0.002110 | 确认覆盖，改善可分辨 |
| 44 | 0 | 0 | 复用频谱，确认覆盖 |
| 3 | 24 | +0.002048 | 确认开隙但未覆盖，改善可分辨 |
| 55 | 32 | +0.001761 | 确认闭隙，改善可分辨 |
| 9 | 32 | −0.002974 | 确认开隙但未覆盖，裕量下降 |
| 11 | 22 | +0.003638 | 数值未收敛，不计入改善 |
| 63 | 23 | +0.003031 | 中心对照未收敛，不计入改善 |

改善须大于两端不确定度之和的两倍且两端通过数值门。闭隙情况下的负裕量改善不等于确认开隙。七张新掩膜由 M9 密集 MPB 求解，编号 5 和 49 在 M9 独立重放，带边逐值一致；按用户要求未进行本机 WSL 独立 MPB 复核。实际分配计账上界约 11.63 CPU 小时和 0.038 GPU 卡时，低于 50 CPU 小时及 0.5 GPU 卡时预算。[带边图](../../../runs/20261210/EXP-INV-070_202612101854/figures/paired_band_edges.png) · [晶胞图](../../../runs/20261210/EXP-INV-070_202612101854/figures/paired_masks.png) · [独立重放](../../../runs/20261210/EXP-INV-070_202612101854/m9_independent_crosscheck.json) · [资源账目](../../../runs/20261210/EXP-INV-070_202612101854/costs.json)

继续新噪声双频配对试点，分别检验 0.80 交付与双向保守区间；该八对局部结果不证明三种子稳定交付或双向调频。[EXP-INV-071 规格](../../../experiments/research/EXP-INV-071-B8直接裕量新噪声双频试点.md)
