---
title: EXP-INV-676 窗口共同起点方向场
summary: 120 个共同起点的 360 个锚点频率复算一致。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-676
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 窗口共同起点方向场
dataset_scope: 675 五峰最小臂，B3–B4 TE 正方晶格 1/8.9。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-676_202612210537
---

# 窗口共同起点方向场

在 192 FEM 复算第三带主峰、第四带谷及分离的第三带竞争峰。频率最大差为零，方向场能归一化最大偏差 2.17×10⁻¹³。通过 1e-7 判据，进入 677。此处只验证模型输入的一致性。

[逐点误差](../../../runs/20261221/EXP-INV-676_202612210537/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-676_202612210537/verified.sha256)

[方案](../../../experiments/research/EXP-INV-676-窗口共同起点方向场.md) · [统计](../../../runs/20261221/EXP-INV-676_202612210537/metrics.json)
