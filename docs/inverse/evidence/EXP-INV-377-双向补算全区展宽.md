---
title: EXP-INV-377 双向补算全区展宽
summary: 后批 21 个可判起点上，双向排序加补算比原样展宽，但未稳定超过相同排序不补算。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-377
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双向补算全区展宽
dataset_scope: 22 个后批起点的 44 次选择，78 个全区结构，双区减料
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-377_202612200741
---

# 双向补算全区展宽

在 [376](EXP-INV-376-排序与补算交叉验证.md) 冻结的选择上，21 个起点的两项任务和三组对照均可判。下表为双向排序加自身差距补算 HH 相对各对照的有符号带宽增量，按起点配对，单位为归一化频率的百万分之一。

| 对照 | 均值 | 98.33% 区间 | 44 次中选择不同 |
|---|---:|---:|---:|
| 原样 | 4347 | [1507, 7817] | 44 |
| 直接相加并按自身差距补算 AA | 109 | [10, 262] | 6 |
| 双向排序不补算 Hnone | 13 | [−69, 95] | 5 |

主比较未通过。HH、AA、Hnone 各有一次未决，分别有 35、35、36 次正带宽，原样 36 次。第 6 个编号对应的两项修改 13、15 的采样误差分别为 0.001213 和 0.001430。分辨率误差均小于 0.0005。保留首轮，另做 [391 补算](../../../experiments/research/EXP-INV-391-双区减料未决补算.md)。

M9 作业 8839720 使用 78 核 2550 秒。仅验证各法选中结构，未计算八个候选的全区最优值。[逐项](../../../runs/20261220/EXP-INV-377_202612200741/design.csv) · [核验](../../../runs/20261220/EXP-INV-377_202612200741/design.sha256)

[方案](../../../experiments/research/EXP-INV-377-双向补算全区展宽.md) · [统计](../../../runs/20261220/EXP-INV-377_202612200741/metrics.json)
