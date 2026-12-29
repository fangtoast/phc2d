---
title: EXP-INV-076 B8 停滞晶胞单像素诊断
summary: 三对中一对改善刚超过数值门，另两对裕量下降。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-11
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-076
evidence_level: solver_replay
evidence_date: 2026-12-11
evidence_scope: 三张定向单像素子代和一张 M9 独立重放
dataset_scope: EXP-INV-075 的 20262383 停滞母本
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261211/EXP-INV-076_202612110900
---

<!--
  Record the stalled-mask single-flip diagnosis.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-076 B8 停滞晶胞单像素诊断

**三对中一对物理裕量可分辨改善，原确认解保留，达到本项局部诊断门；改善仅比阈值高约 0.000002，另外两对裕量均下降。** 这支持进一步研究候选搜索，但不足以证明纯噪声交付或双向调频。[规格](../../../experiments/research/EXP-INV-076-B8停滞晶胞单像素诊断.md) · [逐对证据](../../../runs/20261211/EXP-INV-076_202612110900/results.json)

| 目标 | 编号 | 裕量变化 | 改善阈值 | 判定变化 | 可分辨改善 |
| --- | ---: | ---: | ---: | --- | --- |
| 0.76 | 11 | −0.000451 | 0.000546 | 未中 → 未中 | 否 |
| 0.76 | 63 | +0.000960 | 0.000958 | 覆盖 → 覆盖 | 是 |
| 0.80 | 24 | −0.000216 | 0.001155 | 未中 → 未中 | 否 |

对 EXP-INV-075 的四张停滞母本检查梯度前八个单像素候选，其中三张具有代理正增益；分别选代理增益最大者作 M9 配对复核。第四张没有发现正增益，未新增求解。两端须通过数值门且增幅大于两端不确定度之和的两倍，才计改善；三个候选均为定向开发样本。[代理检查](../../../runs/20261211/EXP-INV-075_202612110700/stagnation_probe.json)

改善案例在 M9 独立重放，带边最大差异为零；实际分配 7.01 CPU 小时，候选生成零 GPU，低于 40 CPU 小时预算。[重放](../../../runs/20261211/EXP-INV-076_202612110900/m9_independent_crosscheck.json) · [账目](../../../runs/20261211/EXP-INV-076_202612110900/costs.json) 下一步应保留两例反向结果，设计对未参与选例的晶胞的独立配对诊断；有限波矢采样不构成连续布里渊区认证。
