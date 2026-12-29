---
title: EXP-INV-542 远端双模态连续追踪
summary: 59410 的形状分支仅去料便出现投影反转，交互分支需联合修改。形状分支联合路径未通过相邻步连续性指标。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-542
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 远端双模态连续追踪
dataset_scope: 两个起点四个掩膜，固定远端波矢，三条逆介电常数插值路径，双网格
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-542_202612202009
---

# 远端双模态连续追踪

59410 的两个分支在联合交换路径上都只有一次投影反转，发生位置差异明显。两网格的反转步数完全一致。36833 所有路径都保持原第三带与当前第三带重叠更大。

| 59410 分支 | 操作 | 首次反转步数 / 32 | 256 网格最小带间隔 | 最小相邻同序投影 |
|---|---|---:|---:|---:|
| 形状 | 仅加 | 无 | 0.001872 | 0.999 |
| 形状 | 仅减 | 6 | 0.001892 | 0.906 |
| 形状 | 联合 | 5 | 0.001897 | 0.896 |
| 交互 | 仅加 | 无 | 0.002076 | 1.000 |
| 交互 | 仅减 | 无 | 0.002143 | 0.919 |
| 交互 | 联合 | 23 | 0.002143 | 0.911 |

所有采样路径上原第三带留在第三、第四带子空间的投影权重均超过 0.998。形状分支联合路径的最小相邻投影低于 0.9，未通过预设判据。两条联合路径的最小间隔分别出现在第 1 步和起点。投影反转表明模态特征改变，无法据此断言能带交叉。543 将原结构和加减料位置交叉组合，缩小插值步长复核。

[逐例](../../../runs/20261220/EXP-INV-542_202612202009/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-542_202612202009/verified.sha256)

[方案](../../../experiments/research/EXP-INV-542-远端双模态连续追踪.md) · [统计](../../../runs/20261220/EXP-INV-542_202612202009/metrics.json)
