---
title: EXP-INV-458 等面积位置评分跨起点迁移
summary: 联合模型得到 60 个正宽，低于始终更新的 62 个，未通过迁移判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-458
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等面积位置评分跨起点迁移
dataset_scope: 456 八组冻结评分，452 的 78 对终点，287 点 FEM 回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-458_202612201428
---

# 等面积位置评分跨起点迁移

两条续搜路径均生成后，用共同起点的场和局部几何给差异位置打分，再相加选择终点。联合模型在 16 组选择更新，取得 60 个正宽。几何模型和学习场模型各 59 个，更新场直接评分 61 个，始终选旧 58 个，始终更新及事后择优均为 62 个。

联合模型相对始终选旧的平均宽度差为 +0.000127，98.75% 区间为 [0.000003, 0.000294]。相对始终更新为 −0.000160，区间为 [−0.000388, 0.000026]，4 胜 16 负。相对更新场直接评分及学习场的区间也跨零。单位置分数相加尚未证明能提高多位置决策质量。以始终更新作为后续基线，保留六个更新退步的样本分析失效原因。

[选择](../../../runs/20261220/EXP-INV-458_202612201428/choices.npz) · [逐例结果](../../../runs/20261220/EXP-INV-458_202612201428/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-458_202612201428/verified.sha256)

[方案](../../../experiments/research/EXP-INV-458-等面积位置评分跨起点迁移.md) · [统计](../../../runs/20261220/EXP-INV-458_202612201428/metrics.json)
