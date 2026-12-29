---
title: EXP-INV-175 新母系设计冻结
summary: 32 个母系三项任务的五种方法共冻结 244 个不同推荐，待物理验证。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-175
evidence_level: data_acceptance
evidence_date: 2026-12-19
evidence_scope: 推荐身份、规则与分片一致性，未求解子体
dataset_scope: 174 前 32 个验证母系及末两组计时样本
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-175_202612191104
---

# 新母系设计冻结

[174 的母系顺序](EXP-INV-174-新母系几何隔离.md)中，前 32 组的三项设计任务各由五种方法推荐一次。480 次推荐对应 244 个不同掩膜。另两组计时样本有 13 个不同推荐，不进入正式比较。

为避免既有检查点选模可能接触验证母系，专门用 800 个 v51 开发晶胞拟合核代理和几何公式，未用验证标签选参数。完整公式系数复现了 166 的拟合。后续比较随机、填充率、去相位、完整公式和核代理。等推荐次数下，复用结果可节省复算开销，实际时间需分别核算。

M9 分配 8 核 40 秒，四种并行设置的首八组结果一致，4 个单线程进程每次处理一个母体最快。WSL Ubuntu 的 meep_env 核对 34 片、掩膜与全部选择。下一步用末两组及其原始结构计时，再确定加密 MPB 分片和预算。当前没有物理增益结论。

[方案](../../../experiments/research/EXP-INV-175-新母系设计冻结.md) · [分片摘要](../../../runs/20261219/EXP-INV-175_202612191104/results.json) · [推荐清单](../../../runs/20261219/EXP-INV-175_202612191104/selection.csv) · [计时](../../../runs/20261219/EXP-INV-175_202612191104/metrics.json)
