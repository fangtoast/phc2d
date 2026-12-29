---
title: EXP-INV-523 对角去料双格响应
summary: 对角双格去料在 50/51 个晶胞中使第四带固定点升幅低于单格相加，52034 例外。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-523
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角去料双格响应
dataset_scope: 520 的 51 个首处分歧晶胞，原样十三点峰谷位置，192 与 256 网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-523_202612201830
---

# 对角去料双格响应

固定晶胞和波矢，计算去掉两格的频移减去两次单格频移之和。每个起点分别平均对角与非相邻格对。下列单位为归一化频率的百万分之一。

| 起点组 | 网格 | 第四带对角残差 | 对角减非相邻 | 差值的 99.375% 配对区间 |
|---|---:|---:|---:|---:|
| 494 | 192 | −74.6 | −67.3 | [−103.4, −35.3] |
| 494 | 256 | −75.3 | −68.0 | [−102.9, −36.6] |
| 511 | 192 | −80.9 | −72.2 | [−95.1, −51.7] |
| 511 | 256 | −81.6 | −72.9 | [−95.8, −52.9] |

四项对角残差本身的区间上端也均小于零，达到预设判据。两档均有 50/51 个起点的对角残差为负。52034 的 3936 与 4001 两格在 256 网格分别升高 211.4 和 170.8，同时去料升高 386.9，残差 +4.7。总升幅和非加性应分开判断。

68 对对角格所在小块的其余两格均为一格介质、一格空气。524 改变该背景检验适用边界。这里仅考察固定波矢和去料，不能直接推断等面积设计的全区带隙。

[逐对](../../../runs/20261220/EXP-INV-523_202612201830/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-523_202612201830/verified.sha256)

[方案](../../../experiments/research/EXP-INV-523-对角去料双格响应.md) · [统计](../../../runs/20261220/EXP-INV-523_202612201830/metrics.json)
