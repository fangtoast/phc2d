---
title: EXP-INV-682 远处竞争峰逐点剔除
summary: 保留新增峰让 574974 带宽增加 0.000612，517466 则小幅退步。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-682
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 远处竞争峰逐点剔除
dataset_scope: 517466、574974 两个特选起点，B3–B4 TE 正方晶格 1/8.9，192 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-682_202612210556
---

# 远处竞争峰逐点剔除

去掉新增峰后，两例均改变等面积修改的选址。574974 的带隙仍然打开，说明该峰影响带宽，尚不能把开隙归因于它。

| 起点 | 五峰带宽 | 去掉新增峰 | 保留新增峰的带宽增量 | 差异像素 |
|---|---:|---:|---:|---:|
| 517466 | −0.002840 | −0.002805 | −0.000035 | 10 |
| 574974 | +0.002309 | +0.001697 | +0.000612 | 16 |

574974 去掉新增峰时第三带最高处在 (−0.19129, −0.02841) 附近。保留后移至 (0, −0.5)，第三带最高频降低 0.000231，第四带最低频提高 0.000381。去掉其他任一竞争峰时三次带宽差均约为 0.000150。517466 保留新增峰后由 (−0.5, 0) 限制第三带，去掉第二个竞争峰的损失更大，约 0.001078。两个原始标签不足以描述修改后的所有竞争者。

每次删峰都重新初始化并优化，因此差值包括路径变化。后续以 685 拆分具体换位。两例按已知频率筛选，只解释这两例的离散搜索结果。

[逐组带边](../../../runs/20261221/EXP-INV-682_202612210556/contrast.csv) · [频谱与位置](../../../runs/20261221/EXP-INV-682_202612210556/response.npz) · [核验](../../../runs/20261221/EXP-INV-682_202612210556/verified.sha256)

[方案](../../../experiments/research/EXP-INV-682-远处竞争峰逐点剔除.md) · [统计](../../../runs/20261221/EXP-INV-682_202612210556/metrics.json)
