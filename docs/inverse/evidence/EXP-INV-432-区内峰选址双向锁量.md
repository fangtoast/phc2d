---
title: EXP-INV-432 区内峰选址双向锁量
summary: 逐步固定增料量后，区内峰选址在两套日程下均改善十三点宽度
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-432
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 区内峰选址双向锁量
dataset_scope: 420 标记组 15 个起点，两套增料日程与两种选址，192 网格十三点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-432_202612201129
---

# 区内峰选址双向锁量

同一步数、同一步增料量下，加入第三带区内竞争峰的选址方法在两套日程下均通过局部比较。表中宽度差为十三点选址减四点选址，两者均在同一组十三点评价。

| 冻结日程 | 改善数 | 平均宽度差及 97.5% 区间 | 正宽数变化 |
|---|---:|---|---|
| 原四点方案 | 15/15 | 0.002020 [0.001071, 0.003314] | 1 → 1 |
| 原区内峰方案 | 14/15 | 0.002808 [0.001519, 0.004333] | 0 → 1 |

后者唯一退步的是 17 号，同样增加 24 个像素，宽度减少 0.000370。两套日程使用同一批起点。结果支持选址贡献，尚不能排除共享评价点位的影响。[433](../../../experiments/research/EXP-INV-433-锁量区内峰选址全区复核.md) 对新增 30 个交叉终点做全区复核。

[逐例配对](../../../runs/20261220/EXP-INV-432_202612201129/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-432_202612201129/verified.sha256)

[方案](../../../experiments/research/EXP-INV-432-区内峰选址双向锁量.md) · [统计](../../../runs/20261220/EXP-INV-432_202612201129/metrics.json)
