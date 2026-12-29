---
title: EXP-INV-636 新母系方向选址实测耗时
summary: 方向预选使选址及独立有限元验算合计耗时降低 25.31%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-636
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新母系方向选址实测耗时
dataset_scope: 87 个五峰起点，M9 每片 32 个单线程进程，16 个双片作业配对计时。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-636_202612210341
---

# 新母系方向选址实测耗时

方向预选的时间收益集中在选址。两种方案各自复现 634 的全部 87 个设计终点，掩膜一致，共同补峰前的带宽最大绝对差为零。

| 平均秒数 | 全边界 | 方向预选 | 节省率与作业区块重抽 95% 区间 |
|---|---:|---:|---|
| 选址及换位 | 37.10 | 4.81 | 87.03% [86.56%, 87.52%] |
| 独立全区验算 | 85.26 | 86.59 | −1.55% [−3.20%, 0.01%] |
| 合计 | 122.36 | 91.40 | 25.31% [24.01%, 26.54%] |

全边界先跑与方向先跑的合计节省率分别为 26.83% 与 23.75%。预设计时判据通过。重跑分配 193.01 核时，已作废的首批不纳入统计。起点生成、训练、进程池启动、排队、归档和独立 MPB 不在计时内。

634 共同补峰后方向预选平均带宽比全边界低 12.89 个归一化频率百万分之一。需结合 635 判断独立求解下的设计代价，当前不能主张无损加速。

[配对计时](../../../runs/20261221/EXP-INV-636_202612210341/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-636_202612210341/verified.sha256)

[方案](../../../experiments/research/EXP-INV-636-新母系方向选址实测耗时.md) · [统计](../../../runs/20261221/EXP-INV-636_202612210341/metrics.json)
