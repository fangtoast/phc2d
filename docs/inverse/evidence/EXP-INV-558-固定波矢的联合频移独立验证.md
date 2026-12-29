---
title: EXP-INV-558 固定波矢的联合频移独立验证
summary: 两起点四分支三档 MPB 均确认五轮联合修改在固定波矢额外压低第三带频率。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-558
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 固定波矢的联合频移独立验证
dataset_scope: 550 跟踪组四分支各七个掩膜，557 补点后固定两处波矢，三档 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-558_202612202117
---

# 固定波矢的联合频移独立验证

在每个分支最终结构的第三带峰位置，分别计算五轮改动单独作用于原样的频移。把这五个频移相加，低估了联合修改压低频率的幅度。四个分支均通过三档同号与两倍极差判据。

| 分支 | 192 | 256 | 320 | 320 第四带额外抬升 |
|---|---:|---:|---:|---:|
| 36833 形状 | 1091 | 1091 | 1090 | 43 |
| 36833 完整 | 836 | 838 | 839 | 325 |
| 59410 形状 | 1038 | 1028 | 1023 | 279 |
| 59410 交互 | 1439 | 1439 | 1439 | 24 |

单位为归一化频率的百万分之一。前三列为第三带额外压低量。59410 两分支在 320 网格新增位置的局部宽度为 0.001413、0.001557，未发现与 551 冲突的负宽。固定点复核未重新搜索全区。

即使排除取极值位置变化，仍有明显的联合效应。四个分支只来自两个已优化过的起点，且峰位由终点确定。下一步应在新起点上提前选择波矢，对比相邻和分散的等量修改，检验该效应能否在设计前预测。不能由本例推断具体几何机制或普遍增益。

[逐例](../../../runs/20261220/EXP-INV-558_202612202117/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-558_202612202117/verified.sha256)

[方案](../../../experiments/research/EXP-INV-558-固定波矢的联合频移独立验证.md) · [统计](../../../runs/20261220/EXP-INV-558_202612202117/metrics.json)
