---
title: EXP-INV-194 局部厚度与响应残差
summary: 加入局部厚度、对侧距离和绕行路径后，没有一组同时改善两个迁移案例。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-194
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 局部厚度与响应残差
dataset_scope: 191 的 288 个已揭盲有限元两点交换
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-194_202612191558
---

# 局部厚度与响应残差

在 774 上加入全部几何量，平均绝对误差由 45.31 降到 31.07，迁移到另外两例却都变差。表内为竞争值变化的平均绝对误差，单位为归一化频率的百万分之一。

| 预测方式 | 774 拟合 | 206 迁移 | 776 迁移 |
|---|---:|---:|---:|
| 原始场响应 | 148.89 | 175.77 | 32.63 |
| 场响应线性校准 | 45.31 | 159.45 | 56.03 |
| 校准加局部厚度 | 37.58 | 165.82 | 39.03 |
| 校准加对侧距离 | 34.37 | 220.42 | 86.10 |
| 校准加绕行路径 | 43.63 | 161.31 | 53.78 |
| 校准加全部特征 | 31.07 | 211.04 | 68.12 |

四格内的短轴弦长、沿接触边法向的深度、去掉局部块后的邻居绕行距离均未通过双例改善条件。这只检验了线性修正。保留未经拟合的场响应作跨结构基线，独立验证时分开评价排序与绝对误差。

WSL Ubuntu meep_env 回放，重新核对场预测、子体摘要与各组误差，无新增求解。

[方案](../../../experiments/research/EXP-INV-194-局部厚度与响应残差.md) · [指标](../../../runs/20261219/EXP-INV-194_202612191558/metrics.json) · [核验](../../../runs/20261219/EXP-INV-194_202612191558/verification.log)
