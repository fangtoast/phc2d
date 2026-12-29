---
title: EXP-INV-650 次峰双带联合追踪
summary: 从偏离高对称点的高峰同时追踪两条带，六例退步全部拦截，误弃降为零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-650
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 次峰双带联合追踪
dataset_scope: 87 个已见起点，同组 FEM 回放与新增 192 FEM 搜索。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-650_202612210414
---

# 次峰双带联合追踪

从离开高对称点的第三带高点出发，在起点和终点的共同窗口里找第三带峰与第四带谷。按合并参考，第四轮拦截六次退步且保留全部改善，通过本组探索判据。

| 阶段 | 额外细网格测点 | 拦截 | 误弃 | 相对 644 平均带宽增量（百万分之一） |
|---|---:|---:|---:|---:|
| 644 直接 | 0 | 4 | 1 | 0 |
| 第一轮 | 2124 | 4 | 1 | 0 |
| 第二轮 | 5018 | 6 | 1 | 2.26 |
| 第三轮 | 8478 | 6 | 1 | 2.26 |
| 第四轮 | 11778 | 6 | 0 | 4.59 |

第二轮开始拒绝 332145 和 402834。第四轮 336855 从估计退步转为改善 0.000140，与合并参考改善 0.000203 方向一致。各阶段正宽均为 35，平均额外测点约 135 个，未验证净加速。区域选择受已见反例启发，后续用 651 检查独立求解下的变化。

[逐例](../../../runs/20261221/EXP-INV-650_202612210414/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-650_202612210414/verified.sha256)

[方案](../../../experiments/research/EXP-INV-650-次峰双带联合追踪.md) · [统计](../../../runs/20261221/EXP-INV-650_202612210414/metrics.json)
