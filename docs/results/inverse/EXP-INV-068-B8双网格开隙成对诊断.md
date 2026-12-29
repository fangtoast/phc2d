---
title: EXP-INV-068 B8 双网格开隙成对诊断
summary: 双网格引导均可增宽，加密网格未达到成对优势门槛。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-068
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 八个选定闭隙母本、双网格配对及两张 M9 独立重放
dataset_scope: EXP-INV-067 修正组 0.80 输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-068_202612101753
---

<!--
  Record paired B8 proxy-grid width guidance.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-068 B8 双网格开隙成对诊断

**17×17 引导未达到相对 9×9 的预设物理增宽门。** 八对中只有一对的增宽超过两端不确定度之和的两倍，另有一对以同一判据更窄；未达到至少四对增宽的条件。两种引导相对闭隙母本均有 8/8 张可分辨增宽，各有两张确认覆盖 0.80。[冻结规格](../../../experiments/research/EXP-INV-068-B8双网格开隙成对诊断.md) · [逐对结果](../../../runs/20261210/EXP-INV-068_202612101753/physical_comparison_summary.json)

| 宽度引导代理网格 | 相对母本可分辨增宽 | 确认开隙 | 确认覆盖 0.80 | 闭隙 / 开闭隙未判定 |
| --- | --- | --- | --- | --- |
| 9×9 | 8/8 | 4 | 2 | 3 / 1 |
| 17×17 | 8/8 | 3 | 2 | 3 / 2 |

两种引导均使八张输出的 B8 上沿与 B9 下沿中点向低频移动，且移动量超过母本和输出的不确定度之和；中位移动量分别为 −0.00686 和 −0.00665。闭隙结构使用的是带边中点。编号 5 从 9×9 未覆盖变为 17×17 确认覆盖，编号 44 则从确认覆盖变为确认闭隙，说明目标位置和开隙都需要逐张核查。[中点诊断](../../../runs/20261210/EXP-INV-068_202612101753/midpoint_diagnostic.json) · [带边图](../../../runs/20261210/EXP-INV-068_202612101753/figures/paired_band_edges.png) · [晶胞图](../../../runs/20261210/EXP-INV-068_202612101753/figures/paired_masks.png)

16 张新掩膜由 M9 密集 MPB 求解；两种网格各选编号 11 的一张通过数值门的输出，在 M9 独立重放，带边逐值一致。这两张的开闭隙状态均未判定，目标均确认未覆盖。按用户要求未进行本机 WSL 独立 MPB 复核。累计预留 38 分配 CPU 小时，实际计入工作进程上界约 12.94 CPU 小时、0.114 GPU 卡时。[独立重放](../../../runs/20261210/EXP-INV-068_202612101753/m9_independent_crosscheck.json) · [资源账目](../../../runs/20261210/EXP-INV-068_202612101753/costs.json)

不将加密网格直接扩展到纯噪声批；继续以相同母本比较后置中心引导及直接目标裕量引导。局部扰动的确认解不计作新的纯噪声交付。[后置中心诊断](../../../experiments/research/EXP-INV-069-B8开隙后目标恢复诊断.md) · [直接裕量诊断](../../../experiments/research/EXP-INV-070-B8直接裕量成对诊断.md)
