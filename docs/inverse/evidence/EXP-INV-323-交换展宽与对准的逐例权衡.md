---
title: EXP-INV-323 交换展宽与对准的逐例权衡
summary: 两档分别有 42/64 和 47/62 个请求同时展宽和偏离目标。原场选路未稳定超过固定交换。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-323
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交换展宽与对准的逐例权衡
dataset_scope: 300 两档完整起点的全区 MPB 推荐谱与 298 分支前四点场
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-323_202612200304
---

# 交换展宽与对准的逐例权衡

对同一起点和目标，连续两次等量交换介质（SS）比每次只增或只减（UU）常能扩大带隙，同时让带隙中心离目标更远。目标裕量等于半宽减去中心绝对偏差，只有半宽增量超过额外偏差时，这类展宽才增加裕量。

| 每步像素 | 请求 | 展宽且更偏 | 两项变化均超过误差估计之和 | 展宽且更偏中裕量提高 |
|---|---:|---:|---:|---:|
| 32 | 64 | 42 | 38 | 24 |
| 64 | 62 | 47 | 40 | 34 |

沿用 [300](EXP-INV-300-等量两步全区验证.md) 的 32 和 31 个完整起点，每个起点评价两个目标。误差估计只用于敏感性分析。分支前用四点场预测第一步裕量，选择预测较高的路径，再取该路径原有的覆盖得分推荐。下表为选路后全区裕量的平均增量及按起点配对的 98.75% 区间，单位为归一化频率的百万分之一。

| 每步像素 | 相对固定 SS | 相对固定 UU |
|---|---:|---:|
| 32 | 299 [−377, 1059] | 417 [74, 1040] |
| 64 | 455 [−452, 1521] | 828 [290, 1546] |

相对 SS 的两个区间均跨零，未通过四项比较。选路后命中为 51 和 53，固定 SS 均为 52。下一步用独立起点检验更新场后的第二步决策，分别评价裕量和覆盖得分。

[方案](../../../experiments/research/EXP-INV-323-交换展宽与对准的逐例权衡.md) · [逐例](../../../runs/20261220/EXP-INV-323_202612200304/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-323_202612200304/metrics.json)
