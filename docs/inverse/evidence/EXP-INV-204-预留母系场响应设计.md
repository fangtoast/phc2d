---
title: EXP-INV-204 预留母系场响应设计
summary: 18 个母系产生 5796 个候选，重选在 54 项请求中改变 15 次首选。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-204
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 预留母系场响应设计
dataset_scope: 174 顺序 80 至 97，母体有限元预测和候选粗算，尚未加密验收
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-204_202612191635
---

# 预留母系场响应设计

**四点重选在 54 项请求中改变了 15 次推荐。** 扩大带隙、调准中心、覆盖目标后扩大带隙分别改变 6、6、3 次。比较对象为固定母体极值的同一场响应模型。继[203](EXP-INV-203-带边重选独立求解复核.md)的压力样本后，这批按预留顺序直接取样。是否选得更好由 [205 全区加密](../../../experiments/research/EXP-INV-205-场响应三任务加密验证.md) 判定。

九种方法共享 5796 个候选，486 次推荐与 54 条原样记录去重为 239 个结构。四点场法用 18 个母体的 72 个 FEM 128 点，三个响应版本合计约 21.90 进程秒。直接物理对照在 161 个核代理入围结构上求解 644 个 FEM 64 点，约 25.61 进程秒。两者网格、点数不同，均共享任务间信息。单独核算的几何特征和模型打分约 1.05 进程秒。以上均不含候选生成和最终验算。

M9 18 核 46 秒。WSL Ubuntu meep_env 复核母系摘要、候选唯一性、场响应估算和三项排序。最终收益须计入未决样本及验算成本。

[方案](../../../experiments/research/EXP-INV-204-预留母系场响应设计.md) · [推荐](../../../runs/20261219/EXP-INV-204_202612191635/choice_map.csv) · [统计](../../../runs/20261219/EXP-INV-204_202612191635/metrics.json) · [核验](../../../runs/20261219/EXP-INV-204_202612191635/verification.log)
