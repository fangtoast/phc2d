---
title: EXP-INV-395 优先校准第三带峰位
summary: 62 点内优先校准原样第三带，误选从五次降到一次，学习未胜过周期核。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-395
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 优先校准第三带峰位
dataset_scope: 26 个开发起点，208 次第二步选择
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-395_202612200902
---

# 优先校准第三带峰位

从各修改方案调出一个测点，先在原样增加三个第三带候选峰位，再让三种修改共用原样测到的参考点外最高位置。三种峰位方案均纠正四次误选，剩余误选均为请求 48 的单向首步 64 像素例。原样峰值平均低估及选择损失以归一化频率的百万分之一计。

| 方法 | 峰值低估 | 方向误判 | 误选 | 新增误选 | 平均损失 |
|---|---:|---:|---:|---:|---:|
| 直接评分 | — | 2 | 5 | 0 | 36.79 |
| 优先复核暂优 | — | — | 2 | 1 | 13.04 |
| 优先补第四带谷 | 506.87 | 2 | 7 | 2 | 85.00 |
| 周期核补第三带峰 | 149.90 | 0 | 1 | 0 | 2.66 |
| 纯谱学习补峰 | 132.31 | 0 | 1 | 0 | 2.66 |
| 谱与几何学习补峰 | 134.50 | 0 | 1 | 0 | 2.66 |

各法均覆盖 185 次。纯谱学习相对直接评分、暂优复核及周期核的平均损失差 98.33% 区间为 [−87.44, 0]、[−41.50, 0]、[0, 0]。均未通过。峰值定位误差下降尚未改善选择，结果也不能单独区分补原样和子体共享峰位的贡献。

[379](../../../experiments/research/EXP-INV-379-独立双目标未决复核.md) 补算前冻结剩余六个起点的 48 次选择，含直接评分、补谷及三种补峰。模型仅在前 26 个起点上拟合，无共同掩膜。这是按首轮数值未决选出的补充组，不能替代新起点验证。[冻结记录](../../../runs/20261220/EXP-INV-395_202612200902/frozen.csv) · [摘要](../../../runs/20261220/EXP-INV-395_202612200902/frozen.sha256)

[开发逐项](../../../runs/20261220/EXP-INV-395_202612200902/details.csv) · [核验](../../../runs/20261220/EXP-INV-395_202612200902/verified.sha256)

[方案](../../../experiments/research/EXP-INV-395-优先校准第三带峰位.md) · [统计](../../../runs/20261220/EXP-INV-395_202612200902/metrics.json)
