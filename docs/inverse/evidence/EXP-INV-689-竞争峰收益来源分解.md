---
title: EXP-INV-689 竞争峰收益来源分解
summary: 五峰方案减少了第三带竞争峰造成的损失，新增开隙均来自原样四点未漏峰组。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-689
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 竞争峰收益来源分解
dataset_scope: 675 的 120 组 B3–B4 TE 临界起点，192 FEM 回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-689_202612210619
---

# 竞争峰收益来源分解

五峰与单峰在 54 组选择不同，其中 49 组带宽更大、5 组更小。全体 120 组开隙数从 32 增至 38。按归一化频率的百万分之一计，固定在原峰原谷上比较，五峰平均少 483.697。第三带其他峰接替造成的损失减少 1089.770，第四带其他谷造成的损失增加 12.933，全网格净增 593.141（分项独立取整）。

原结构四点漏峰的 54 组中仅 9 组改选，开隙均为 2 组。其余 66 组中 45 组改选，开隙从 30 增至 36。原结构漏峰不能解释新增开隙。用同一响应模型预判单峰编辑后有竞争峰反超的 54 组恰为改选组，这一对应受选址算法影响。下一步用编辑后的实际远峰检查预测。

[逐例](../../../runs/20261221/EXP-INV-689_202612210619/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-689_202612210619/verified.sha256)

[方案](../../../experiments/research/EXP-INV-689-竞争峰收益来源分解.md) · [统计](../../../runs/20261221/EXP-INV-689_202612210619/metrics.json)
