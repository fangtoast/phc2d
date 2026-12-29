---
title: EXP-INV-773 跨目标场能比例与实算偏差
summary: 另一目标估计的单比例在两个方向均降低预测误差，按目标分别估计没有一致优势。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-773
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨目标场能比例与实算偏差
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，384 个起点的 4608 次单组修改与原样五峰五谷。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-773_202612211022
---

# 跨目标场能比例与实算偏差

按 0.44、0.49 分组，几何校准绝对频移总和与场能预测的比值分别为 0.8893、0.8792，实算对场能则为 0.8646、0.8756。实算细分到带号和增减方向后为 0.8378 至 0.9192。约 0.884 是样本加权比例，不能视为材料常数。

| 评价目标 | 原场能中心误差 | 另一目标比例 | 同目标比例 | 原场能宽度误差 | 另一目标比例 | 同目标比例 |
|---|---:|---:|---:|---:|---:|---:|
| 0.44 | 202.42 | 123.04 | 126.02 | 294.24 | 187.51 | 192.74 |
| 0.49 | 243.61 | 156.71 | 153.07 | 355.41 | 244.69 | 239.14 |

单位为归一化频率的百万分之一。另一目标比例相对原场能的四项降幅区间均为正。相同目标比例对 0.49 有额外改善，对 0.44 两项均退步。仅比例估计排除了本组和另一侧数据，基础几何表不变。后续新起点检验应保留共享比例对照。

[逐例](../../../runs/20261221/EXP-INV-773_202612211022/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-773_202612211022/verified.sha256)

[方案](../../../experiments/research/EXP-INV-773-跨目标场能比例与实算偏差.md) · [统计](../../../runs/20261221/EXP-INV-773_202612211022/metrics.json)
