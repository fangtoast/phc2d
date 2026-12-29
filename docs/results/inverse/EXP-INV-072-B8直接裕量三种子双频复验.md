---
title: EXP-INV-072 B8 直接裕量三种子双频复验
summary: 三批均在 0.80 有确认解，但双向调频的三种子验收未通过。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-11
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-072
evidence_level: solver_replay
evidence_date: 2026-12-11
evidence_scope: 三训练种子双频各 64 张原始输出及六张 M9 独立重放
dataset_scope: 冻结检查点 20262381 至 20262383 与独立噪声 20270901 至 20270903
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-072_202612102337
---

<!--
  Record the three-seed B8 verification.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-072 B8 直接裕量三种子双频复验

**0.80 三个种子各有确认解，但双向调频未通过：六个保守 95% 区间下界均为负。** 单种子试点的调频结果未能在三批新噪声中重复。最终目标仍需同时满足稳定交付、B8 调频及既有 B2/B3 调频能力。[冻结规格](../../../experiments/research/EXP-INV-072-B8直接裕量三种子双频复验.md) · [汇总证据](../../../runs/20261210/EXP-INV-072_202612102337/results.json)

| 训练种子 | 输入频率 | 确认命中 | 确认未中 | 未判定 | 去重确认解 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20262381 | 0.76 | 13 | 42 | 9 | 13 |
| 20262381 | 0.80 | 19 | 34 | 11 | 19 |
| 20262382 | 0.76 | 13 | 45 | 6 | 13 |
| 20262382 | 0.80 | 17 | 40 | 7 | 17 |
| 20262383 | 0.76 | 11 | 44 | 9 | 11 |
| 20262383 | 0.80 | 9 | 42 | 13 | 9 |

同一训练种子两个输入频率以 64 个匹配噪声及后验随机流配对，每张原始输出按两个目标交叉评分。目标 0.76 的保守区间下界依次为 −0.14765、−0.12775、−0.26260；目标 0.80 依次为 −0.06934、−0.04886、−0.17915。区间跨零意味着本批不能确认调频收益，不等于证明模型完全不响应目标。逐候选带边和评分见各种子目录的 `cross_scored.csv`。

六张代表晶胞经 M9 独立重放，带边最大差异为 0；实际分配计账上界为 226.00 CPU 小时和 1.842 GPU 卡时，在冻结预算内。采样使用 RTX 5090，CPU/MPB 求解在 M9。未判定样本影响保守区间，四张预选例的高分辨率诊断进行中，作为独立证据保留原批次判定。[第一种子逐候选](../../../runs/20261210/EXP-INV-072_202612102337/seed_20262381/cross_scored.csv) · [第二种子逐候选](../../../runs/20261210/EXP-INV-072_202612102337/seed_20262382/cross_scored.csv) · [第三种子逐候选](../../../runs/20261210/EXP-INV-072_202612102337/seed_20262383/cross_scored.csv) · [诊断规格](../../../experiments/research/EXP-INV-073-B8未收敛分辨率诊断.md)
