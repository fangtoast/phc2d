---
title: EXP-INV-295 频移分量学习
summary: 分类型缩放改善当步平均选择损失，分量学习未通过固定双频三项对照。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-295
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 频移分量学习
dataset_scope: 16 个训练起点，32 个开发起点，首次分歧的四点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-295_202612200120
---

# 频移分量学习

旧起点 1536 次修改归并为 1261 对不同的母体与动作。统一缩放系数 0.740。减料、交换、增料分别为 0.727、0.660、0.760。交换的整体平移、带间差、带内残差分别拟合为 0.419、0.671、0.718。系数描述已选动作的响应，不能作材料常数使用。

| 目标 | 原场 | 统一缩放 | 分类型 | 三分量 | 总选单向 |
|---|---:|---:|---:|---:|---:|
| 固定 | 0.005667 | 0.004034 | 0.003144 | 0.004203 | 0.008138 |
| 等距 | 0.008036 | 0.003215 | 0.002547 | 0.001904 | 0.004923 |

表中为当步平均选择损失，原场与始终交换同分。固定目标分歧对中，分类型使半宽差、中心偏差之差的平均绝对误差从 0.001290、0.001711 降至 0.000669、0.000777。三分量相对三项对照的配对区间均跨零，未通过。

事后逐个删去起点，分类型相对原场的平均改善保持正值，但相对统一缩放只在 2 个起点胜、4 个负。46 号占全部正改善的 92.3%，删去后平均改善变为 −0.000228。暂不推广更细的校准。[296](EXP-INV-296-首次分歧选路径.md) 核查当步判断与终点表现。

[方案](../../../experiments/research/EXP-INV-295-频移分量学习.md) · [系数](../../../runs/20261220/EXP-INV-295_202612200120/model.json) · [指标](../../../runs/20261220/EXP-INV-295_202612200120/metrics.json) · [逐起点影响](../../../runs/20261220/EXP-INV-295_202612200120/influence.json)
