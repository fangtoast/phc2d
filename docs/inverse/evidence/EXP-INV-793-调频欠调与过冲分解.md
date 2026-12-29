---
title: EXP-INV-793 调频欠调与过冲分解
summary: 调频收益集中在改变修改数量的起点，主要表现为欠调减少。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-793
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 调频欠调与过冲分解
dataset_scope: 750 已揭晓的 336 个新起点，按共同开隙 231 个分解误差。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-793_202612211132
---

# 调频欠调与过冲分解

相对原多峰谷，校准新达标 18 个、丢失 5 个。改变增减数量的 112 个起点新增 17 个、丢失 5 个。数量相同只换位置的 22 个新增 1 个，无损失。其余 202 个推荐相同。目标 0.44 与 0.49 各净增 7 和 6 个。修改数量变化也可能伴随换位，需用 772 区分。

按原中点到目标的方向分解，欠调减少 0.00013617，过冲增加 0.00000672。对两种方法实际推荐的掩膜等权比较，校准将同一动作的中点预测平均绝对误差从 0.001706 降到 0.001004。预测更准仍有开隙回退风险。

[逐例](../../../runs/20261221/EXP-INV-793_202612211132/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-793_202612211132/verified.sha256)

[方案](../../../experiments/research/EXP-INV-793-调频欠调与过冲分解.md) · [统计](../../../runs/20261221/EXP-INV-793_202612211132/metrics.json)
