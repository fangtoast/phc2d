---
title: EXP-INV-324 两侧带边的选址贡献
summary: 12 组改选中，两个模型对双方推荐的极值位置判断都相同。两侧频移都有改进空间。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-324
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 两侧带边的选址贡献
dataset_scope: 317 和 319 已揭盲的 32 个起点、2959 个四点 FEM 动作
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-324_202612200317
---

# 两侧带边的选址贡献

[319](EXP-INV-319-独立极值选点验证.md) 中邻域模型降低了 B3 选点损失。但在 [317](EXP-INV-317-集中选址与邻域独立验证.md) 的 192 组选址中，只有 12 组换了推荐，带宽 9 组增加、3 组减少。对这 12 组中双方推荐的 24 个动作，两模型预测的 B3 最高点和 B4 最低点逐一相同。

比较两项推荐之间的预测带宽差，从能量模型改用邻域模型后，9 组的差值变化以 B3 频率修正为主，3 组以 B4 为主。该划分描述改选原因，和实际带宽增减是两项统计。

## 哪一侧限制了选址

在所有候选上分别替换 B3 和 B4 频率，把两种替换顺序下的带宽损失降幅取平均。下表按 32 个起点重采样，单位为归一化频率的百万分之一，括号内是探索性 95% 区间。

| 替换方式 | B3 贡献 | B4 贡献 | B3 减 B4 |
|---|---:|---:|---:|
| 能量模型换为邻域模型 | 37.7 [−48.2, 121.8] | −8.8 [−30.5, 10.5] | 46.5 [−45.0, 136.7] |
| 邻域模型换为四点实算 | 193.4 [98.5, 299.9] | 91.2 [11.9, 177.6] | 102.2 [−20.4, 228.9] |

第一行合计改善 28.9，第二行分解尚余的 284.6。两侧的差值区间都跨零。实算替换使用全部候选答案，只能定位误差来源。下一步应分别检验同一起点候选之间的频移差和两条带边误差的抵消程度，再判断是否要改变训练目标。

WSL 核对 317 的全部能量与邻域选择、319 的逐动作极值位置和两组分解恒等式。

[方案](../../../experiments/research/EXP-INV-324-两侧带边的选址贡献.md) · [逐组](../../../runs/20261220/EXP-INV-324_202612200317/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-324_202612200317/metrics.json)
