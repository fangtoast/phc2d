---
title: EXP-INV-442 等量恢复移除片段
summary: 恢复片段可改变竞争峰位置，但多数起点的第四带谷下降更多
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-442
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等量恢复移除片段
dataset_scope: 15 个开发起点，192 网格 FEM 共享 17 点，等量恢复对照
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-442_202612201303
---

# 等量恢复移除片段

7 号补回原先移除的连续 10 像素后，第三带最高点从 (−0.20212, 0.03030) 回到 Y。第三带峰下降 0.001170，第四带谷在 M 下降 0.001763，宽度由 −0.000558 变为 −0.001151。该片段参与峰位竞争，单独恢复它加深了重叠。位置只在共同的 17 个测点内比较。

全部 15 例恢复后两条带边都下降，14 例第四带下降更多，仅 14 号改善宽度。正宽仍为原来的 4 例。相对五次等量随机恢复的平均结果，指定恢复在 13 例宽度更大，均值高出 0.000228，98.33% 区间 [0.000060, 0.000421]。两例存在重复随机对照，去重后区间仍为正。固定频差和峰超额的改善区间均跨零，未通过联合判据。

下一步应同时考虑原峰、竞争峰和第四带谷，检验能否通过保留其他移除位置来减少上带边损失。恢复试验只验证给定交换背景下的作用，不能将效果归因于连通性本身。

[逐例](../../../runs/20261220/EXP-INV-442_202612201303/contrast.csv) · [带边与位置](../../../runs/20261220/EXP-INV-442_202612201303/edges.csv) · [校验](../../../runs/20261220/EXP-INV-442_202612201303/edges.sha256)

[方案](../../../experiments/research/EXP-INV-442-等量恢复移除片段.md) · [统计](../../../runs/20261220/EXP-INV-442_202612201303/metrics.json)
