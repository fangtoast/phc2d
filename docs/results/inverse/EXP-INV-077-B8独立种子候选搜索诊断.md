---
title: EXP-INV-077 B8 独立种子候选搜索诊断
summary: 八对均未达到可分辨改善门，两个原确认解保留。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-11
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-077
evidence_level: solver_replay
evidence_date: 2026-12-11
evidence_scope: 单训练种子双频八对定向候选及两张 M9 独立重放
dataset_scope: EXP-INV-072 的 20262382 双频输出
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261211/EXP-INV-077_202612111200
---

<!--
  Record the independent-seed ranked-flip diagnosis.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-077 B8 独立种子候选搜索诊断

**八对中没有一对达到预设的物理裕量可分辨改善门，两个原确认解保留；未达到至少四对改善的纯噪声小试进入条件。** 四张子代处于未判定状态，不能计作确认覆盖。两张代表经 M9 独立重放，带边逐值一致。[冻结规格](../../../experiments/research/EXP-INV-077-B8独立种子候选搜索诊断.md) · [逐对带边](../../../runs/20261211/EXP-INV-077_202612111200/primary_results.json)

| 目标 | 编号 | 裕量变化 | 改善阈值 | 母本 → 子代 |
| --- | ---: | ---: | ---: | --- |
| 0.76 | 61 | +0.000480 | 0.000698 | 未中 → 未判定 |
| 0.76 | 53 | +0.000115 | 0.000869 | 未中 → 未中 |
| 0.76 | 19 | +0.001131 | 0.001173 | 未中 → 未判定 |
| 0.76 | 32 | 0 | 0.001860 | 覆盖 → 覆盖 |
| 0.80 | 41 | +0.001289 | 0.002057 | 未中 → 未判定 |
| 0.80 | 62 | −0.000635 | 0.000852 | 未中 → 未中 |
| 0.80 | 43 | +0.001519 | 0.001774 | 未中 → 未判定 |
| 0.80 | 23 | −0.000068 | 0.001298 | 覆盖 → 覆盖 |

母本来自未参与选例的训练种子，按每频三个最接近目标的确认未中及一个最接近目标的确认解预先冻结。每张母本从代理梯度排序前八个边界像素中最多选择一个正增益翻转；一张保持原样并复用频谱。改善须两端通过数值门且增幅超过两端不确定度之和的两倍。该定向样本不估计独立纯噪声批次成功率。

两张代表经 M9 独立重放，带边最大差异均为零；实际分配 7.08 CPU 小时，5090 引导循环约 0.0187 GPU 卡时（不含初始化），在冻结预算内。[独立重放](../../../runs/20261211/EXP-INV-077_202612111200/m9_independent_crosscheck.json) · [资源账目](../../../runs/20261211/EXP-INV-077_202612111200/costs.json) 下一步保留本次负结果，利用已有双频配对物理频谱查找调频收益不足的原因。有限波矢采样不构成连续布里渊区认证。
