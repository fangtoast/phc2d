---
title: EXP-INV-067 B8 偏差修正配对试点
summary: 固定偏差修正产生确认解，但单种子双向调频收益区间均跨零。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-067
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 一个训练种子、新噪声逐编号配对及四张 M9 独立重放
dataset_scope: EXP-DAT-195/v51 开发集与七个认证子代母系
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-067_202612101033
---

<!--
  Record the B8 bias-corrected paired pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-067 B8 偏差修正配对试点

**固定偏差修正未通过单种子双向调频门。** 修正组在 0.76 和 0.80 分别确认命中 7/64 和 4/64，但两个方向的保守 95% 配对收益区间均跨零，不能进入该方法的三种子复验。[冻结规格](../../../experiments/research/EXP-INV-067-B8偏差修正新噪声配对试点.md) · [逐候选交叉评分](../../../runs/20261210/EXP-INV-067_202612101033/cross_scored.csv)

| 方法 | 目标 | 确认命中 / 未中 / 未判定 | 去重确认解 | 双频切换收益的保守 95% 区间 |
| --- | --- | --- | --- | --- |
| 未修正 | 0.76 | 3 / 58 / 3 | 3 | [−0.1369, 0.2081] |
| 未修正 | 0.80 | 2 / 59 / 3 | 2 | [−0.1417, 0.1876] |
| 修正 | 0.76 | 7 / 52 / 5 | 7 | [−0.0818, 0.3216] |
| 修正 | 0.80 | 4 / 58 / 2 | 4 | [−0.1736, 0.2081] |

同噪声比较中，修正分别新增四张和两张确认命中，原确认解均保留；相对于未修正组的保守收益区间仍分别为 [−0.1304, 0.2665] 和 [−0.1417, 0.1664]。两目标分别有 38/64、43/64 张修正前后掩膜完全相同。修正组有 43/64、45/64 张确认闭隙，说明仅修正中心偏差尚未解决大量样本的开隙问题。[配对诊断](../../../runs/20261210/EXP-INV-067_202612101033/paired_diagnostic_summary.json) · [完整统计](../../../runs/20261210/EXP-INV-067_202612101033/results.json)

复用全批掩膜在 RTX 5090 重算代理带边，并与已有 M9 密集频谱比较：修正组的 0.76 有 32 张、0.80 有 35 张同时被代理与 M9 判为闭隙；另有 11 张和 10 张代理判为开隙、M9 判为闭隙。该比较以原输出计数，分别有 57 和 60 张物理开闭隙状态明确。代理同网格带宽偏差中位数约 +0.00126 和 +0.00124；密集带边与同网格带边的差异也影响开隙判断。[逐候选代理诊断](../../../runs/20261210/EXP-INV-067_202612101033/proxy_width_diagnostic/predictions.csv) · [诊断账目](../../../runs/20261210/EXP-INV-067_202612101033/proxy_width_diagnostic/costs.json)

对修正组 0.80 预选的 35 张开发样本，以同一掩膜比较 9×9 和 17×17 代理：原 10 张假开隙中，17×17 仍有 5 张判为开隙；15 张 M9 确认开隙均仍被判为开隙，另 10 张近边界闭隙均仍被判为闭隙。样本按已知结果选取，不能作为全批误报率。该检查复用既有频谱，额外消耗约 0.028 GPU 卡时。[冻结名单](../../../runs/20261210/EXP-INV-067_202612101033/proxy_width_diagnostic/grid17_manifest.json) · [逐张对照](../../../runs/20261210/EXP-INV-067_202612101033/proxy_width_diagnostic/grid17_predictions.csv)

175 张去重掩膜以 M9 密集 MPB 求解；四张代表在 M9 分别独立重放，带边逐值一致。按用户要求，后续 CPU 求解不在本机运行，本轮未完成原规格所列 WSL 独立复核。累计资源账目约 149.97 CPU 小时和 1.10 GPU 卡时，其中包括此前停止的本机进程已消耗的 CPU 时间。[独立重放](../../../runs/20261210/EXP-INV-067_202612101033/m9_independent_crosscheck.json) · [账目](../../../runs/20261210/EXP-INV-067_202612101033/costs.json)

下一步分别检查代理自身仍闭隙的结构能否经额外宽度引导打开，以及代理开隙误报能否通过同网格误差和密集带边解释；据此冻结一项开隙改进。B8 三种子调频及新方法的 B2/B3 回退门仍待验证。
