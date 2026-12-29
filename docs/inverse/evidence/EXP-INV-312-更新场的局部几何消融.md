---
title: EXP-INV-312 更新场的局部几何消融
summary: 周围介质占比改善开发集带边预测，覆盖命中数未增加。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-312
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 更新场的局部几何消融
dataset_scope: 302 的 32 个母系、256 个状态，按起点留一
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-312_202612200211
---

# 更新场的局部几何消融

能量校准的误差为 0.0009984，加入修改前八邻域介质占比后为 0.0008341，进一步加入同向和反向修改占比后为 0.0007994。去除介质占比后为 0.0009333，平移邻域半周期后为 0.0009893，无场为 0.0033569。完整模型相对能量校准的配对区间为 [−0.0002569, −0.0001423]，两者均命中 228/256。

32 折中介质占比系数均负。在其他输入相同时，模型预测周围介质越多，增加介质时频率下降越多，移除时上升越少。这是拟合关系。冻结系数后分别在独立起点和已有同量候选上验证。

[方案](../../../experiments/research/EXP-INV-312-更新场的局部几何消融.md) · [汇总](../../../runs/20261220/EXP-INV-312_202612200211/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-312_202612200211/choices.csv)
