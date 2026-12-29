---
title: EXP-INV-762 跨来源相邻响应冻结预测
summary: 从等面积换位迁移到三点加一点，方向模型降低交互预测误差并改善三选一频宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-762
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨来源相邻响应冻结预测
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，384 个已见生成起点，原样五峰五谷的有限元回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-762_202612210936
---

# 跨来源相邻响应冻结预测

方向模型相对总量模型的交互平均绝对误差降低 155.33 个归一化频率百万分之一，97.5% 区间 [135.95,175.14]。方向模型对线性叠加的平均有符号频宽增益 31.71，区间 [24.19,39.77]。768 次比较中 179 次改善、12 次退步。

线性、总量、方向、只选远点距实算最优的平均损失分别为 32.48、16.52、0.77、123.36。所有方法都使用三点和单点实算频移。方向修正只用于相邻组合，764 检验其符号，779 复核扩大网格后的设计效果。

[逐例](../../../runs/20261221/EXP-INV-762_202612210936/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-762_202612210936/verified.sha256)

[方案](../../../experiments/research/EXP-INV-762-跨来源相邻响应冻结预测.md) · [统计](../../../runs/20261221/EXP-INV-762_202612210936/metrics.json)
