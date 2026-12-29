---
title: EXP-INV-073 B8 未收敛分辨率诊断
summary: 四个预选案例中三个通过更高分辨率数值门，原批次判定保持不变。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-11
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-073
evidence_level: solver_replay
evidence_date: 2026-12-11
evidence_scope: 一个种子的四张预选晶胞，M9 高分辨率密集 MPB
dataset_scope: EXP-INV-072 训练种子 20262381 的未收敛案例
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261211/EXP-INV-073_202612110123
---

<!--
  Record the bounded high-resolution diagnostic.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-073 B8 未收敛分辨率诊断

**四张原协议未判定晶胞中，三张在更高分辨率下通过数值门：两张确认覆盖自身目标，一张确认未中；另一张仍未收敛。** 该定向案例支持研究统一复核流程，不能推断全批通过率，也不改变 EXP-INV-072 的原始判定和调频区间。[冻结规格](../../../experiments/research/EXP-INV-073-B8未收敛分辨率诊断.md) · [逐例证据](../../../runs/20261211/EXP-INV-073_202612110123/results.json)

| 输入与目标 | 噪声编号 | 目标裕量 | 总不确定度 | 分辨率误差 | 高分辨率判断 |
| --- | ---: | ---: | ---: | ---: | --- |
| 0.76 | 16 | 0.000895 | 0.000338 | 0.000329 | 确认覆盖 |
| 0.76 | 25 | −0.015180 | 0.000604 | 0.000502 | 未判定 |
| 0.80 | 51 | 0.000657 | 0.000418 | 0.000413 | 确认覆盖 |
| 0.80 | 34 | −0.024590 | 0.000379 | 0.000367 | 确认未中，带隙闭合 |

按冻结规则从首种子原协议分辨率未过门的样本选取正裕量和最大负裕量案例，检查哈希后在 M9 以 192/224/256 分辨率及 9/17/25/33 波矢网格复算。四例均保留原裕量正负方向；单例结果不代表其他未判定样本。有限波矢采样不构成连续布里渊区认证。[逐例与交叉评分](../../../runs/20261211/EXP-INV-073_202612110123/results.csv)

实际分配 23.02 CPU 小时，零 GPU，在 40 CPU 小时上限内。高分辨率复核应预先冻结适用样本规则、误差和配对评分，并同时保留原协议结果；调频收益与 B2/B3 能力仍需独立验证。[资源账目](../../../runs/20261211/EXP-INV-073_202612110123/costs.json)
