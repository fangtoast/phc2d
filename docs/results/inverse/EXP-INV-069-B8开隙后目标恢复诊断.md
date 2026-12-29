---
title: EXP-INV-069 B8 开隙后目标恢复诊断
summary: 中心引导保住已有确认解，但可分辨裕量提升未达预设门。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-069
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 八个宽度引导输出与中心恢复配对及两张 M9 独立重放
dataset_scope: EXP-INV-068 的 9×9 引导输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-069_202612101842
---

<!--
  Record paired B8 center recovery diagnosis.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-069 B8 开隙后目标恢复诊断

**后置中心引导未达到预设的裕量提升门。** 八对中两对的目标裕量提高超过两端不确定度之和的两倍，低于至少四对的门槛；两个母本确认解均保留，但掩膜均未发生变化。[冻结规格](../../../experiments/research/EXP-INV-069-B8开隙后目标恢复诊断.md) · [逐对结果](../../../runs/20261210/EXP-INV-069_202612101842/results.json)

| 编号 | 变化像素 | 目标裕量变化 | 输出判断 |
| --- | ---: | ---: | --- |
| 11、5、49、44 | 0 | 0 | 复用母本频谱；49、44 保持确认覆盖 |
| 63 | 24 | +0.00605 | 数值未收敛，不能计入提升 |
| 9 | 32 | +0.02283 | 确认开隙，仍未覆盖目标 |
| 3 | 8 | −0.00070 | 确认闭隙 |
| 55 | 32 | +0.01253 | 确认闭隙，裕量变化可分辨 |

裕量按两带边相对 0.80 的最小距离计算，闭隙情况下可为负；可分辨改善不等于确认开隙或目标覆盖。四张发生变化的掩膜由 M9 密集 MPB 求解；编号 9 和 3 在 M9 独立重放，带边逐值一致。按用户要求未进行本机 WSL 独立 MPB 复核。[带边图](../../../runs/20261210/EXP-INV-069_202612101842/figures/center_band_edges.png) · [晶胞图](../../../runs/20261210/EXP-INV-069_202612101842/figures/center_masks.png) · [独立重放](../../../runs/20261210/EXP-INV-069_202612101842/m9_independent_crosscheck.json) · [资源账目](../../../runs/20261210/EXP-INV-069_202612101842/costs.json)

累计预算上限 50 分配 CPU 小时及 0.5 GPU 卡时；实际分配计账上界约 10.97 CPU 小时及 0.062 GPU 卡时。继续同批母本的直接目标裕量对照；局部扰动不计作纯噪声交付。[EXP-INV-070 规格](../../../experiments/research/EXP-INV-070-B8直接裕量成对诊断.md)
