---
title: EXP-INV-854 等界面位置响应跨步长验证
summary: 增加介质时方向模型对近远位置频移差的误差约降四分之三，移除介质时未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-854
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 等界面位置响应跨步长验证
dataset_scope: 61 个噪声组、366 个起点，2928 个等界面配对修改
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-854_202612212206
---

# 等界面位置响应跨步长验证

近远位置保持修改点数和界面长度相同。下表为带边中点差的平均绝对误差，单位为归一化频率的百万分之一。

| 方向与点数 | 总量 | 方向 | 方向法符号正确率 |
|---|---:|---:|---:|
| 增加 4 | 251.26 | 62.29 | 75.4% |
| 增加 24 | 251.43 | 62.41 | 73.8% |
| 移除 4 | 51.09 | 44.90 | 83.1% |
| 移除 24 | 52.53 | 45.13 | 83.6% |

六项主比较中只有增加介质的两项通过。移除时总量法符号正确率分别为 89.1% 和 88.8%，两项选址损失也更小。两方向均未证明方向法能更好预测位置效应随步长的变化。后续应区分位置效应和额外修改的交互。M9 用 676.32 核时，WSL 复核全部分片。

[逐例](../../../runs/20261221/EXP-INV-854_202612212206/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-854_202612212206/verified.sha256)

[方案](../../../experiments/research/EXP-INV-854-等界面位置响应跨步长验证.md) · [统计](../../../runs/20261221/EXP-INV-854_202612212206/metrics.json)
