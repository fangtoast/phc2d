---
title: EXP-INV-363 调频未决分项复核
summary: 五个终点全部补判，三圈连续命中 25 个，重启 12 个，未证实三圈相对简单连续方法的优势。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-363
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 调频未决分项复核
dataset_scope: 347 的 137 个去重终点中补判 5 个，覆盖 13 项原未决判定
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-363_202612200645
---

# 调频未决分项复核

## 六步调频补判

[347](EXP-INV-347-六步调频终点全区复核.md) 的四个采样未决终点扩至 41 网格，另一个分辨率未决终点改用 192、224、256。五个终点均通过原阈值。以下为补充结果，保留首次验证的未决记录。

| 方法 | 0.44 命中 | 0.49 命中 | 合计 / 64 | 裕量超过两误差之和 |
|---|---:|---:|---:|---:|
| 三圈连续 | 9 | 16 | 25 | 24 |
| 一圈连续 | 9 | 15 | 24 | 23 |
| 仅能量连续 | 9 | 15 | 24 | 23 |
| 三圈重启 | 3 | 9 | 12 | 11 |

32 个起点全部可配对。三圈连续比重启多命中 20.31 个百分点，97.5% 区间为 10.94 至 29.69 个百分点。平均裕量增加 0.026735，区间为 0.022391 至 0.031495。两项均支持连续收益。三圈比仅能量、一圈的平均裕量分别低 0.000818 和 0.000806，未证实三圈独立收益。只比较六步终点。

M9 作业 8839143 使用 8 核 2662 秒。WSL 核验原谱继承、分片和加密极值。256 项原目标、方法和结构身份保持一致，除 13 项补判外逐行不变。

[方案](../../../experiments/research/EXP-INV-363-调频未决分项复核.md) · [结果](../../../runs/20261220/EXP-INV-363_202612200645/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-363_202612200645/cases.csv) · [核验](../../../runs/20261220/EXP-INV-363_202612200645/outputs.sha256)
