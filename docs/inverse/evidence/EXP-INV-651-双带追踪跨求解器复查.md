---
title: EXP-INV-651 双带追踪跨求解器复查
summary: 四轮追踪新增决定未在独立 MPB 中复现稳定收益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-651
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 双带追踪跨求解器复查
dataset_scope: 650 已锁定的 87 组决定，按 635 双方有效的 85 组比较。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-651_202612210427
---

# 双带追踪跨求解器复查

644 直接方案与四轮追踪均拦截 4 例，其中 3 例超过保守误差。四轮多误弃 1 例，该差异未超过保守误差。保守正宽均为 32，相对无条件接受的平均带宽增量从 49.42 降至 47.60 个归一化频率百万分之一。跨求解器复现判据未通过。

| 变化起点 | 第四轮操作 | MPB 修改增量 | 两结构保守误差和 | 判断 |
|---|---|---:|---:|---|
| 332145 | 保留原样 | +60 | 2183 | 终点未决 |
| 402834 | 保留原样 | +155 | 665 | 与 FEM 反向，差异未超误差 |
| 336855 | 接受修改 | +281 | 3133 | 起点未决 |

表中单位同上。未决行仅作数值诊断，不计入比较。变化全部落在误差敏感区域。下一步在两求解器共享的候选峰谷位置上，分别检查找峰差异和同点分辨率误差，再判定是否需要四轮追踪。

[逐例](../../../runs/20261221/EXP-INV-651_202612210427/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-651_202612210427/verified.sha256)

[方案](../../../experiments/research/EXP-INV-651-双带追踪跨求解器复查.md) · [统计](../../../runs/20261221/EXP-INV-651_202612210427/metrics.json)
