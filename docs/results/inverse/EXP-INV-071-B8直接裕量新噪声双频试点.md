---
title: EXP-INV-071 B8 直接裕量新噪声双频试点
summary: 直接裕量方法在一个训练种子的新噪声批中通过交付与双向调频试点门，三种子验证进行中。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-071
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 一个训练种子、两方法各两频率各 64 张原始输出及四张 M9 独立重放
dataset_scope: 训练种子 20262381 的冻结检查点与新噪声 20269901
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-071_202612102118
---

<!--
  Record the paired new-noise direct-margin pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-071 B8 直接裕量新噪声双频试点

**直接裕量方法在一个训练种子的新噪声批中达到试点门：0.80 确认命中 12/64，0.76↔0.80 两个方向的保守 95% 区间下界均为正。** 这支持进行三种子复验，尚不能证明三种子稳定交付或调频。[冻结规格](../../../experiments/research/EXP-INV-071-B8直接裕量新噪声双频试点.md) · [逐候选交叉评分](../../../runs/20261210/EXP-INV-071_202612102118/cross_scored.csv)

| 方法 | 输入频率 | 确认命中 | 确认未中 | 未判定 | 去重确认解 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 宽度引导对照 | 0.76 | 2 | 57 | 5 | 2 |
| 宽度引导对照 | 0.80 | 3 | 58 | 3 | 3 |
| 直接裕量 | 0.76 | 20 | 42 | 2 | 20 |
| 直接裕量 | 0.80 | 12 | 46 | 6 | 12 |

两频率和两方法使用逐编号匹配的初始噪声及后验随机流，未筛选原始输出。对每个目标频率，将输入该频率的输出与输入另一频率的配对输出按同一目标交叉评分。直接裕量方法对目标 0.76 和 0.80 的收益保守区间下界分别为 **0.08079** 和 **0.01417**；宽度引导对照分别为 −0.14173 和 −0.18013。两方法之间的配对命中收益下界分别为 −0.00560 和 −0.07214，因此本批不能据此声称方法间优势具有统计显著性。[汇总及区间](../../../runs/20261210/EXP-INV-071_202612102118/results.json)

去重后共新增 255 张密集频谱。两方法、两目标各选一张代表在 M9 独立重放，带边最大差异不超过 0.000000060，四张均与原判断一致；依用户要求未在本机执行 CPU 求解。实际分配计账上界为 158.79 CPU 小时和 0.721 GPU 卡时，低于本阶段 500 CPU 小时和 2 GPU 卡时预算。[代表晶胞与带边](../../../runs/20261210/EXP-INV-071_202612102118/figures/representative_masks_and_edges.png) · [复核](../../../runs/20261210/EXP-INV-071_202612102118/m9_independent_crosscheck.json) · [账目](../../../runs/20261210/EXP-INV-071_202612102118/costs.json)

下一步按冻结方法和新噪声开展三个训练种子的 B8 双频验证；每种子 0.80 至少一张确认解，且两个方向的保守区间下界均为正，才通过对应目标。[EXP-INV-072 规格](../../../experiments/research/EXP-INV-072-B8直接裕量三种子双频复验.md)
