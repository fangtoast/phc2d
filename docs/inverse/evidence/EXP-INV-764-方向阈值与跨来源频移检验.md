---
title: EXP-INV-764 方向阈值与跨来源频移检验
summary: 相邻交互频移的正负可由局部方向分量预测，四组平衡准确率为 89.05% 至 95.19%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-764
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 方向阈值与跨来源频移检验
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，384 个已见生成起点，原样五峰五谷的有限元回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-764_202612210943
---

# 方向阈值与跨来源频移检验

用 763 在等面积换位中拟合的方向系数预测同向修改。增加介质时第三、四带平衡准确率分别为 91.74%、89.05%，移除介质为 95.19%、90.73%。四个 98.75% 区间下界均超过 0.5。超出训练能量范围的子集中，仅增加第三带同时满足两类样本量和区间要求。

分带、两带合并、仅用另一带的平均三选一带宽损失分别为 1.04、1.01、1.02 个归一化频率百万分之一。当前不能据此确定必须分带拟合。下一步以更密网格检验设计效益。

[逐例](../../../runs/20261221/EXP-INV-764_202612210943/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-764_202612210943/verified.sha256)

[方案](../../../experiments/research/EXP-INV-764-方向阈值与跨来源频移检验.md) · [统计](../../../runs/20261221/EXP-INV-764_202612210943/metrics.json)
