---
title: EXP-INV-375 保留起点补算分配
summary: 22 个保留起点上复核 11 个请求，最小差距规则选对 43/44，学习法 42/44。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-375
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 保留起点补算分配
dataset_scope: 366 第 33 至 54 个起点，44 次四点带宽八选一
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-375_202612200731
---

# 保留起点补算分配

## 学习分配能否超过简单规则？

每个起点的原样和十个单项共用。固定 [374](EXP-INV-374-有限预算双终点复核.md) 的模型参数，仅用单项结果锁定 44 个请求中需要复核的 11 个，再读取组合谱计分。

| 规则 | 补算终点数 | 选中最优 / 44 | 平均损失 × 10⁶ |
|---|---:|---:|---:|
| 不复核 | 0 | 38 | 48.33 |
| 等概率期望 | 22 | 39.5 | 36.25 |
| 预测极差最大 | 22 | 41 | 14.75 |
| 前两名差距最小 | 22 | 43 | 3.54 |
| 学习分配 | 22 | 42 | 5.63 |
| 全部复核前两名 | 88 | 44 | 0 |

学习法相对最小差距规则的损失差为 +2.09，98.33% 配对区间为 [0, 8.37]，单位同表。未通过主要比较。首选仅错六次，前两名覆盖全部四点最优动作。当前优先保留简单差距规则。下一步需核查双向排序相对简单相加能否让更多最优动作进入前两名。

M9 作业 8839608 用 22 核 78 秒完成 594 次四点 FEM。WSL 校验结构、谱、场张量、分配及预算。为评价所有候选，实际求解了全部组合。表中预算是策略回放所需的额外谱数，不代表实测加速。

[方案](../../../experiments/research/EXP-INV-375-保留起点补算分配.md) · [冻结分配](../../../runs/20261220/EXP-INV-375_202612200731/locked.json) · [结果](../../../runs/20261220/EXP-INV-375_202612200731/metrics.json) · [核验](../../../runs/20261220/EXP-INV-375_202612200731/verified.sha256)
