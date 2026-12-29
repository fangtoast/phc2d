---
title: EXP-INV-318 邻域与极值选点
summary: 两带较大选点错误减少，平均选点损失的区间仍含零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-318
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻域与极值选点
dataset_scope: 218 的 32 个开发起点，2954 次单向编辑，按起点留一
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-318_202612200231
---

# 邻域与极值选点

邻域模型减少较大的四点选点错误，但两条带均未通过预设的平均损失判据。对 B3 取最高点，B4 取最低点。选点损失为实算极值与模型选中位置实算频率的绝对差，先按面积和方向分组再等权。损失超过 0.0005 记一次较大错误。

| 方法 | B3 平均损失（百万分之一） | B3 较大错误 | B4 平均损失（百万分之一） | B4 较大错误 |
|---|---:|---:|---:|---:|
| 沿用原位置 | 778.4 | 474 | 289.2 | 167 |
| 原场公式 | 137.5 | 149 | 66.9 | 60 |
| 能量校准 | 112.6 | 121 | 54.9 | 42 |
| 加同向邻域 | 111.6 | 120 | 54.9 | 42 |
| 加介质占比 | 105.3 | 108 | 53.6 | 40 |
| 完整邻域 | 104.8 | 108 | 49.8 | 36 |

完整邻域减能量的 97.5% 配对区间按表中单位为 B3 [−20.29, 0.65]、B4 [−15.52, 0]。判断是否发生转移和选对极值位置是两项任务。B3 的 474 次转移中，检出从 361 增到 374，误报从 52 降到 49。B4 的 167 次转移中，检出从 144 降到 142，误报从 22 降到 18。

原公式复现 218 的 504 次 B3 转移预测和 385 次检出。只在四个波矢中重选仍可能漏掉 774 一类偏移极值。下一步在 317 的新起点上复核选点损失。

[方案](../../../experiments/research/EXP-INV-318-邻域与极值选点.md) · [逐动作选点](../../../runs/20261220/EXP-INV-318_202612200231/points.csv) · [指标](../../../runs/20261220/EXP-INV-318_202612200231/metrics.json)
