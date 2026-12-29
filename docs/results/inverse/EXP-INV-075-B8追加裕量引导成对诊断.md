---
title: EXP-INV-075 B8 追加裕量引导成对诊断
summary: 八对中三对物理裕量可分辨改善，局部扩展门未通过。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-11
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-075
evidence_level: solver_replay
evidence_date: 2026-12-11
evidence_scope: 单训练种子双频八个定向母本与两张 M9 独立重放
dataset_scope: EXP-INV-072 的 20262383 纯噪声输出
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261211/EXP-INV-075_202612110700
---

<!--
  Record the paired extended-margin diagnosis.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-075 B8 追加裕量引导成对诊断

**追加八步直接裕量引导后，八对中三对的物理裕量可分辨改善，两个母本确认解均保留；未达到预设的四对改善门。** 两个原确认未中的母本分别转为确认覆盖 0.76 和 0.80。四张掩膜未改变，不能将这些定向局部结果当作新噪声批次的交付证据。[规格](../../../experiments/research/EXP-INV-075-B8追加裕量引导成对诊断.md) · [逐对证据](../../../runs/20261211/EXP-INV-075_202612110700/results.json)

| 目标 | 编号 | 变化像素 | 裕量变化 | 两端判定 | 可分辨改善 |
| --- | ---: | ---: | ---: | --- | --- |
| 0.76 | 29 | 20 | +0.001730 | 未中 → 覆盖 | 是 |
| 0.76 | 1 | 2 | +0.000296 | 未中 → 未判定 | 否 |
| 0.76 | 11 | 0 | 0 | 未中 → 未中 | 否 |
| 0.76 | 63 | 0 | 0 | 覆盖 → 覆盖 | 否 |
| 0.80 | 24 | 0 | 0 | 未中 → 未中 | 否 |
| 0.80 | 40 | 12 | +0.004064 | 未中 → 覆盖 | 是 |
| 0.80 | 28 | 0 | 0 | 未中 → 未中 | 否 |
| 0.80 | 1 | 4 | +0.003015 | 覆盖 → 覆盖 | 是 |

改善要求两端通过数值门且裕量增幅大于两端不确定度之和的两倍。新增四张密集频谱，另四张复用已有结果；两张新增代表经 M9 独立重放，带边最大差异为零。M9 实际分配 6.65 CPU 小时；RTX 5090 引导循环 0.0713 卡时，不含初始化。预算上限分别为 50 CPU 小时和 0.5 GPU 卡时。[重放](../../../runs/20261211/EXP-INV-075_202612110700/m9_independent_crosscheck.json) · [资源账目](../../../runs/20261211/EXP-INV-075_202612110700/costs.json)

下一步需针对四张代理引导停滞的母本寻找有效扰动，保留本次不利结果与原门槛。有限波矢采样不构成连续布里渊区认证。[项目当前状态](../../../PROJECT_MAP.md)
