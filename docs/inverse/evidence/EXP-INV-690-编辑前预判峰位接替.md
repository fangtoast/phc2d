---
title: EXP-INV-690 编辑前预判峰位接替
summary: 局部几何校准降低两批编辑后远峰超出量的预测误差。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-690
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 编辑前预判峰位接替
dataset_scope: 629 与 675 的 87 和 120 组单峰编辑，192 FEM 已见样本回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-690_202612210620
---

# 编辑前预判峰位接替

在 427 个测点中，距原峰至少 1/8 且比编辑后原峰处高出 0.0005 以上即记为一次显著反超。下表各列依次对比原始峰差、场能响应、局部几何校准响应。

| 组数 | 实际反超 | 检出 | 误报 | 超出量正部平均绝对误差（百万分之一） |
|---|---|---|---|---|
| 87 | 28 | 3 / 24 / 25 | 0 / 3 / 1 | 986.79 / 572.21 / 429.37 |
| 120 | 47 | 1 / 44 / 45 | 0 / 6 / 5 | 1238.36 / 816.45 / 596.05 |

两种响应法对实际反超样本的远峰邻域定位均为 28/28 和 45/47。场能响应解释了大部分检出改善，几何校准主要改善超出量估计。此次回放使用已见的模型选址，仍需在独立结构上确认预测能否改善最终设计。

[逐例](../../../runs/20261221/EXP-INV-690_202612210620/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-690_202612210620/verified.sha256)

[方案](../../../experiments/research/EXP-INV-690-编辑前预判峰位接替.md) · [统计](../../../runs/20261221/EXP-INV-690_202612210620/metrics.json)
