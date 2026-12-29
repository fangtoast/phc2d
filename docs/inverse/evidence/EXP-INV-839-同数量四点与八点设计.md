---
title: EXP-INV-839 同数量四点与八点设计
summary: 方向法同数量八点比四点多调准 14 个，但少一个开隙，联合选择恢复开隙并多调准一个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-839
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 同数量四点与八点设计
dataset_scope: 360 个 B3–B4 TE 生成起点，追加 592 个有限元验证结构。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-839_202612211717
---

# 同数量四点与八点设计

方向法四点、八点、八点对应的四点原型、联合选择的开隙数分别为 249、249、248、250，调准数为 30、44、28、45，覆盖数为 134、136、133、136。三个任务各自选址。调频时八点相对四点新增 15 个、损失 1 个，0.44 由 16 到 24，0.49 由 14 到 20。调频方案的开隙数从 249 降至 248，未通过预设条件。

对八点推荐去掉后加的四点再比较，追加四点净增 16 个调准且无损失。保留两种步长相对单用八点的三项平均得分均通过。八点方向法相对八点总量法多调准 1 个，覆盖数相同，平均调频和覆盖得分通过，带宽未通过。应保留联合选择，并以 840 复核。

[逐例](../../../runs/20261221/EXP-INV-839_202612211717/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-839_202612211717/verified.sha256)

[方案](../../../experiments/research/EXP-INV-839-同数量四点与八点设计.md) · [统计](../../../runs/20261221/EXP-INV-839_202612211717/metrics.json)
