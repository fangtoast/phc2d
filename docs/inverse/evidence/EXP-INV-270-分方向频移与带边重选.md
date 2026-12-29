---
title: EXP-INV-270 分方向频移与带边重选
summary: 四系数降低频移误差和转移误报，未改善四点带宽选择。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-270
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 分方向频移与带边重选
dataset_scope: 218 训练 2954 个单向编辑，242 评价 1482 个单向编辑
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-270_202612192311
---

# 分方向频移与带边重选

对增加介质的 B3、B4 估计频移分别乘 0.800、0.953，对移除介质分别乘 0.726、0.694。评价组四点频移平均绝对误差从 0.001649 降至 0.001020。278 次四点内转移中，检出从 253 降至 241，误报从 58 降至 16。

| 评价组方法 | 选中平均有符号带宽 |
|---|---:|
| 固定锚 | 0.018250 |
| 一阶重选 | 0.020154 |
| 竞争权重 1.15 | 0.020135 |
| 全局缩放 | 0.020154 |
| 仅方向 | 0.020222 |
| 仅带号 | 0.020154 |
| 方向与带号 | 0.020103 |

四系数相对一阶重选在 32 个训练母系留一中 2 胜 4 负，均差 −0.000079。16 个评价母系中 0 胜 1 负，均差 −0.000051。平均相对带隙由 3.978% 降至 3.969%，与候选最优的平均带宽差由 0.000285 增至 0.000337。固定方向面积后，移除 32 像素有一胜，增加 32 像素有三负，另四组无带宽变化。仅方向属于次要对照。四点有限元候选内仍有多少可提升空间，应与四点外漏差分开评估。

[方案](../../../experiments/research/EXP-INV-270-分方向频移与带边重选.md) · [系数](../../../runs/20261219/EXP-INV-270_202612192311/weights.json) · [留一](../../../runs/20261219/EXP-INV-270_202612192311/loo.json) · [评价](../../../runs/20261219/EXP-INV-270_202612192311/test.json) · [逐例](../../../runs/20261219/EXP-INV-270_202612192311/test.csv) · [核验](../../../runs/20261219/EXP-INV-270_202612192311/verification.log)
