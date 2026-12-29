---
title: EXP-INV-174 新母系几何隔离
summary: v51 验证集的 100 个 B3 母系均通过与开发组的几何排重，已冻结候选顺序。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-174
evidence_level: data_acceptance
evidence_date: 2026-12-19
evidence_scope: 身份与几何排重，未评价设计效果
dataset_scope: v51 验证集 B3–B4 母体与开发及生成参考库
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-174_202612190927
---

# 新母系几何隔离

v51 验证划分的 100 个 B3 母体全部保留，超过预定的 32 组门槛。与 7200 个开发晶胞没有共享组，和这些晶胞、034 的 576 个生成结构及验证母体彼此之间，均未找到周期平移和 D4 变换后差异不超过 2% 的配对。母体顺序按种子 174 固定。

这一结果支持在新几何上构造干预。验证集可能曾用于模型选择，不能作为全项目从未见过的盲测集。下一步先核查代理模型的训练与选模来源，冻结三点规则和等预算候选，再计算新编辑的带边。

M9 在相同样本上比较四组配置，8 进程、每进程单线程、每次分配一项最快。32 片共占用约 0.104 分配核时。WSL Ubuntu 的 meep_env 核对输入输出摘要、分片覆盖及保留顺序。

[方案](../../../experiments/research/EXP-INV-174-新母系几何隔离.md) · [候选顺序](../../../runs/20261219/EXP-INV-174_202612190927/results.json) · [分片计时](../../../runs/20261219/EXP-INV-174_202612190927/metrics.json)
