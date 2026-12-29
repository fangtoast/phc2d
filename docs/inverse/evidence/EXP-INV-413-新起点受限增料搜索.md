---
title: EXP-INV-413 新起点受限增料搜索
summary: 新起点受限增料下联合正宽 11 例，未稳定优于固定峰谷
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-413
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 新起点受限增料搜索
dataset_scope: 33 个新双峰临界起点，四点有限元冻结搜索，40 像素主上限
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-413_202612201021
---

# 新起点受限增料搜索

33 个原样在 192 网格四点均非正宽。冻结 128 网格选中的结构后复算。主上限 40 像素，自由联合相对固定的平均宽度差区间跨零，双对照未通过。以下宽度差按归一化频率的百万分之一计。

| 方法 | 40 上限正宽 | 平均新增像素 | 联合减该法平均差及 97.5% 区间 | 64 上限正宽 |
|---|---:|---:|---:|---:|
| 固定峰谷 | 8 | 28.48 | +438 [−44,969] | 11 |
| 自由联合 | 11 | 24.48 | 0 | 11 |
| 逐步锁量 | 11 | 31.15 | +422 [145,736] | 12 |

相对逐步锁量，联合提高平均宽度，正宽数持平。放宽至 64 像素时，联合相对固定和逐步锁量的平均差分别为 +19、−13，区间均跨零。该结果与 [411](EXP-INV-411-累计增料上限复算.md) 的受限增料趋势部分一致。各方法实际增料不同。全部 40 上限终点及原样由 [414](../../../experiments/research/EXP-INV-414-受限增料新起点全区复核.md) 复核。

[逐例](../../../runs/20261220/EXP-INV-413_202612201021/choices.csv) · [核验](../../../runs/20261220/EXP-INV-413_202612201021/verified.sha256)

[方案](../../../experiments/research/EXP-INV-413-新起点受限增料搜索.md) · [统计](../../../runs/20261220/EXP-INV-413_202612201021/metrics.json)
