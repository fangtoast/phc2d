---
title: EXP-INV-643 七点拒绝退步换位
summary: 高对称点拦截两例退步，余下四例需要进一步定位。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-643
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 七点拒绝退步换位
dataset_scope: 634 已见的 87 个方向限额终点，按起点回放有限元带宽。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-643_202612210339
---

# 七点拒绝退步换位

四个高对称点单独检查就能拦住 311359 和 345049，保住一个原有带隙。并入原三锚点没有继续改善。六例退步仍漏过四例，包括 441348。下表的平均差以无条件接受方向限额换位为基准，单位为归一化频率的百万分之一。

| 换位后检查 | 总查询位置 | 拦截退步 | 误弃改善 | 正宽数 | 平均差 |
|---|---:|---:|---:|---:|---:|
| 不检查 | 0 | 0 | 0 | 34 | 0 |
| 原锚点 | 261 | 0 | 0 | 34 | 0 |
| 高对称点 | 348 | 2 | 0 | 35 | 20.71 |
| 两者并集 | 415 | 2 | 0 | 35 | 20.71 |
| 锚点加分散点 | 609 | 1 | 0 | 35 | 12.15 |

并集的描述性 95% 区间为 [0,53.56]，去掉提出假设的 311359 后平均差为 8.66。同时比较直接设计与限额设计耗费 798 个位置，平均差为 29.67，正宽仍为 35。以上均为已见样本回放。644 将用粗网格寻找偏离高对称点的峰谷，再用细网格复算。635 独立求解回传后另查决策是否保留。

[逐例选择](../../../runs/20261221/EXP-INV-643_202612210339/choices.csv) · [核验](../../../runs/20261221/EXP-INV-643_202612210339/verified.sha256)

[方案](../../../experiments/research/EXP-INV-643-七点拒绝退步换位.md) · [统计](../../../runs/20261221/EXP-INV-643_202612210339/metrics.json)
