---
title: EXP-INV-654 加密峰谷双求解复核
summary: 共同位置加密后五组方向稳定，两组未通过联合判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-654
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 加密峰谷双求解复核
dataset_scope: 653 七个案例，256 和 320 网格 MPB 与 FEM 复查。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-654_202612210441
---

# 加密峰谷双求解复核

332145、402834、311359、345049 和 441348 都稳定退步。原 256 网格的同位置频率最大复算差为 MPB 5.96×10⁻⁸、FEM 零。表中为有符号带宽增量，单位为归一化频率百万分之一。

| 起点尾号 | MPB 320 | FEM 320 | 结论 |
|---|---:|---:|---|
| 332145 | −54.8 | −56.8 | 退步 |
| 336855 | +287.7 | +232.7 | 653 定位未通过 |
| 402834 | −166.8 | −164.6 | 退步 |
| 311359 | −1054.2 | −1032.2 | 退步 |
| 345049 | −842.5 | −753.6 | 退步 |
| 350347 | −66.8 | −2.0 | 求解器差异过大 |
| 441348 | −1307.5 | −1299.4 | 退步 |

两种求解器均支持 336855 改善，但原定位置稳定条件仍缺。655 单独复查。350347 的 FEM 增量接近零，不能仅凭符号认定拦截有收益。此处为同组事后诊断，不替代 635 的独立比较。

[逐例](../../../runs/20261221/EXP-INV-654_202612210441/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-654_202612210441/verified.sha256)

[方案](../../../experiments/research/EXP-INV-654-加密峰谷双求解复核.md) · [统计](../../../runs/20261221/EXP-INV-654_202612210441/metrics.json)
