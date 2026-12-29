---
title: EXP-INV-633 新母系边界响应复算
summary: 方向模型限额复算后有 65/87 个终点与全边界方法相同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-633
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新母系边界响应复算
dataset_scope: 新母系 87 组，三锚点 192 FEM 单位置响应。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-633_202612210244
---

# 新母系边界响应复算

全量对照逐一复算 30168 个位置，每种限额法仅读取预选的 2784 个位置（9.23%）。在相同配对与至多七次换位条件下，对数能量、局部几何、方向模型分别复现全边界法 35、47、65 个终点。方向法与几何法分别独有 21 和 3 个复现，方向法与对数能量法分别独有 32 和 2 个。不复算的方向法仅复现 6 个。

六组 522 个终点共 337 个不同掩膜。全边界对照是三处频移线性叠加下的贪心搜索，不能当作全局最优。名单访问比例不能换算为端到端加速。634 全区重搜与 635 独立求解按原判据评价全部终点，包括不一致的 22 例。

[路径](../../../runs/20261221/EXP-INV-633_202612210244/contrast.csv) · [终点](../../../runs/20261221/EXP-INV-633_202612210244/targets.npz) · [核验](../../../runs/20261221/EXP-INV-633_202612210244/verified.sha256)

[方案](../../../experiments/research/EXP-INV-633-新母系边界响应复算.md) · [统计](../../../runs/20261221/EXP-INV-633_202612210244/metrics.json)
