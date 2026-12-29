---
title: EXP-INV-289 双频收益拆分
summary: 全区完整配对中，固定目标的收益差主要来自搜索选出的结构变化。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-289
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双频收益拆分
dataset_scope: 32 个预留起点的四点 FEM 推荐与 27 个全区完整配对
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-289_202612200105
---

# 双频收益拆分

[288 全区复核](EXP-INV-288-预留双频全区复核.md)的 27 个完整起点中，名义收益差 0.02690 可拆为搜索项 0.02528 [0.00745, 0.04355] 与评分项 0.00163 [−0.01123, 0.01553]。保守口径下对应两项为 0.02834 [0.00999, 0.04705] 和 0.00468 [−0.00917, 0.01943]。括号为完整起点内重采样的 95% 区间。

改变搜索目标后得到的结构差异解释了大部分收益差。固定结构再换评分目标的贡献方向仍不确定。去掉覆盖门槛，两目标的相对带宽增益仍相差 0.02155。仅 4 个起点的初始中心更接近 0.44，不能把频率与初始距离的作用分开。

[名义全区拆分](../../../runs/20261220/EXP-INV-289_202612200105/nominal.json) · [保守全区拆分](../../../runs/20261220/EXP-INV-289_202612200105/conservative.json)

## 四点对照

固定每个目标选出的结构，用两个频率分别评分。四点下交换收益在 0.44 为 0.02995，在 0.49 为 0.00823。两者差值 0.02171 可分解为搜索项 0.02306（95% 区间 0.00880 至 0.03783）和评分项 −0.00134（−0.01184 至 0.00969）。去掉覆盖门槛后，两个目标的相对带宽增益仍相差 0.02527。结果指向不同目标下搜索选出的结构有差别，尚不能区分路径差异和路径内的推荐选择。

初始带边中点更靠近 0.44 的只有 4 个，更靠近 0.49 的有 28 个。0.44 的交换收益在两组分别为 0.01226、0.03247。组间起点不同，无法单独归因于距离。[290](../../../experiments/research/EXP-INV-290-等距双向目标.md) 改为同起点等距目标。以上为四点探索结果。

[方案](../../../experiments/research/EXP-INV-289-双频收益拆分.md) · [配对](../../../runs/20261220/EXP-INV-289_202612200105/proxy.csv) · [汇总](../../../runs/20261220/EXP-INV-289_202612200105/proxy.json)
