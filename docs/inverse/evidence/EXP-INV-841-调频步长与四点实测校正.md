---
title: EXP-INV-841 调频步长与四点实测校正
summary: 追加四点后 235 例中 217 例朝目标移动且未越过，校正没有多获得调准结构。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-841
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 调频步长与四点实测校正
dataset_scope: 839 的方向法八点调频推荐与对应原型，有限元开发回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-841_202612211735
---

# 调频步长与四点实测校正

235 个确实追加且前后开隙的起点中，138 个加介质的中心均下降，平均下降 0.001050，97 个去介质的中心均上升，平均上升 0.001022。两组平均带宽变化为 −0.000331 和 +0.000055。方向一致性限于模型选定的位置。

217 例同向且未越过目标，贡献 15 个新增达标。8 例越过但更近，贡献 1 个。另有 7 例越过且不改善、3 例反向或未动。四点原型调准 28 个，直接八点、按预测选步、四点实测校正均为 44 个，达到这两个方案的达标并集。247 个共同开隙起点的平均绝对误差分别为 0.010098、0.009186、0.009169、0.009163。两种选步相对直接八点均通过，实测校正相对原预测的区间下界为零。

下一步以 840 复核。继续增大修改幅度前，需按剩余频差区分步长不足与已在容差内，避免把未越过目标等同于未达标。

[逐例](../../../runs/20261221/EXP-INV-841_202612211735/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-841_202612211735/verified.sha256)

[方案](../../../experiments/research/EXP-INV-841-调频步长与四点实测校正.md) · [统计](../../../runs/20261221/EXP-INV-841_202612211735/metrics.json)
