---
title: EXP-INV-311 相邻修改的场响应学习
summary: 前一步几何历史的额外收益未通过检验。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-311
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 相邻修改的场响应学习
dataset_scope: 302 的 32 个母系按起点留一
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-311_202612200209
---

# 相邻修改的场响应学习

用每个模式的局部场能量对增减区域加权，分别拟合相对频移。冻结场时，原公式、能量校准、加入当前邻域、再加入历史交互项的带边平均绝对误差依次为 0.0018986、0.0011779、0.0011318、0.0010958。历史项相对当前邻域的差值区间为 [−0.0000943, 0.0000167]。平移历史半周期后误差为 0.0011464。

探索性对照中，更新场加当前几何将误差从更新场原公式的 0.0017478 降至 0.0007994，覆盖命中却从 231 降至 228。下一步拆分几何特征。

[方案](../../../experiments/research/EXP-INV-311-相邻修改的场响应学习.md) · [汇总](../../../runs/20261220/EXP-INV-311_202612200209/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-311_202612200209/choices.csv)
