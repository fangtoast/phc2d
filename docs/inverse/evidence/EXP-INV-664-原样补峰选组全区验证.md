---
title: EXP-INV-664 原样补峰选组全区验证
summary: 原样补峰谷后 3 胜 2 负，正宽和退步数不变，未通过开发目标。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-664
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 原样补峰选组全区验证
dataset_scope: 87 个开发起点，原样及四种子集，192 FEM 全区重搜。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-664_202612210513
---

# 原样补峰选组全区验证

| 相对原 12 点 | 胜 / 负 | 平均带宽差及描述性 95% 区间（百万分之一） |
|---|---:|---:|
| 只补第三带峰 | 2 / 1 | −1.59 [−8.51, 2.93] |
| 只补第四带谷 | 1 / 1 | +2.41 [−0.11, 7.34] |
| 同时补峰谷 | 3 / 2 | +0.81 [−7.57, 8.29] |

四种子集均有 35 组正宽、2 组低于原样。仅追踪当前胜出的峰谷，仍会忽略网格之间的竞争峰。665 单独给次峰分配搜索窗口。

[带宽](../../../runs/20261221/EXP-INV-664_202612210513/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-664_202612210513/verified.sha256)

[方案](../../../experiments/research/EXP-INV-664-原样补峰选组全区验证.md) · [统计](../../../runs/20261221/EXP-INV-664_202612210513/metrics.json)
