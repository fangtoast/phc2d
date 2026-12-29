---
title: EXP-INV-298 两步交换交叉干预
summary: 自选修改量时连续交换平均得分最高，但交换边际收益递减，修改量也更大。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-298
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 两步交换交叉干预
dataset_scope: 273 前 32 个起点两目标，四点 FEM 两步干预
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-298_202612200129
---

# 两步交换交叉干预

全部 64 个请求都在第 23 步结束前选到交换。S 表示等量交换，U 表示单向增料或减料。四条路径从同一分歧前状态出发，每一步均重算物理场。

| 路径 | 含前缀最佳覆盖得分 | 曾覆盖 | 末步覆盖 | 两步平均改动像素数 |
|---|---:|---:|---:|---:|
| SS | 0.06753 | 58 | 58 | 106.88 |
| SU | 0.06443 | 58 | 56 | 92.98 |
| US | 0.05969 | 56 | 56 | 85.36 |
| UU | 0.05330 | 54 | 53 | 56.44 |

SS 相对 SU、US、UU 的平均增益分别为 0.00310、0.00784、0.01423，配对 98.75% 区间下界分别为 0.00115、0.00555、0.01048。第二步用交换代替单向的收益，在第一步交换后为 0.00310，在第一步单向后为 0.00639。交互差 −0.00329，区间 [−0.00663,−0.00028]，不支持两次交换相互增强。

首次严格落后只有 2 例，SS 和 SU 都能在次步反超 UU，无法说明反超必须连续交换。SS 修改量远大于 UU，[299](../../../experiments/research/EXP-INV-299-两步等量交换对照.md) 在同一分歧前状态固定每步修改数。这里仍是四点结果，适用范围限于原策略首先选择交换的状态。

[方案](../../../experiments/research/EXP-INV-298-两步交换交叉干预.md) · [逐例](../../../runs/20261220/EXP-INV-298_202612200129/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-298_202612200129/metrics.json)
