---
title: EXP-INV-653 争议峰谷多起点加密
summary: 六轮补查保留七例增量方向，336855 仍未通过带边移动判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-653
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 争议峰谷多起点加密
dataset_scope: 652 七个案例，256 FEM 共同波矢与六轮局部加密。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-653_202612210440
---

# 争议峰谷多起点加密

六组的四个带边在最后两轮中最大变化低于 10⁻⁵ 且增量方向稳定，336855 的最大变化为 0.0000138，须单列。下表单位为归一化频率百万分之一。

| 起点尾号 | 652 增量 | 加密后增量 | 最后两轮最大带边移动 |
|---|---:|---:|---:|
| 332145 | −43.9 | −58.2 | 0.39 |
| 336855 | +216.8 | +225.4 | 13.80 |
| 402834 | −150.7 | −164.3 | 0.71 |
| 311359 | −1052.9 | −1033.4 | 8.75 |
| 345049 | −752.1 | −749.2 | 0.03 |
| 350347 | −6.1 | −4.9 | 2.32 |
| 441348 | −1655.1 | −1301.0 | 6.28 |

441348 的两处第三带峰在本次采样中分别位于 (−0.31416, 0.02012) 和 (−0.28890, 0.02230)，表明 646 较稀疏位置的同峰判断需要修正。350347 的小增量仍需核对求解器和分辨率。654 复查全部七例，655 单列 336855。

[逐轮](../../../runs/20261221/EXP-INV-653_202612210440/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-653_202612210440/verified.sha256)

[方案](../../../experiments/research/EXP-INV-653-争议峰谷多起点加密.md) · [统计](../../../runs/20261221/EXP-INV-653_202612210440/metrics.json)
