---
title: EXP-INV-840 四点八点与联合选择的独立复核
summary: MPB 中四八联合比四点多调准 11 例，内缩后少一个开隙，调频主比较未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-840
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 四点八点与联合选择的独立复核
dataset_scope: 60 组 360 个起点，复用 815 并追加 1295 个 MPB 结构。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-840_202612211730
---

# 四点八点与联合选择的独立复核

按原样、四点方向、八点方向、四八联合方向排列。开隙任务共同有效 357 例，标称开隙为 237、244、244、244。调频共同有效 358 例，达标为 11、31、40、42。覆盖共同有效 356 例，标称覆盖为 113、126、136、135，内缩后为 111、125、131、130。

联合方向相对四点方向，开隙与覆盖平均得分通过。调频新增 11 例且无达标损失，内缩后共同开隙上的中心绝对误差减少 0.000870，但开隙数从 243 降到 242。联合方向相对联合总量三项平均得分均通过，调频达标仅多 2 个，覆盖相同。余量保护未通过。六档选择应重点核查调频引入的闭隙。

文件数触顶导致原作业 28 片失败。核对 815 双份归档并释放重复展开副本后，按有效检查点续算，两片环境解压内存不足再调整。合计 1387.48 核时，其中非正常退出作业占 917.68 核时，已完成的网格可复用。核验 11674 个阶段和 2764578 个波矢。原作业和续算账单见 [核时](../../../runs/20261221/EXP-INV-840_202612211730/cost.json)。

[逐例](../../../runs/20261221/EXP-INV-840_202612211730/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-840_202612211730/verified.sha256)

[方案](../../../experiments/research/EXP-INV-840-四点八点与联合选择的独立复核.md) · [统计](../../../runs/20261221/EXP-INV-840_202612211730/metrics.json)
