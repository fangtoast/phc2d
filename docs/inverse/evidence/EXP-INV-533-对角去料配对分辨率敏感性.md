---
title: EXP-INV-533 对角去料配对分辨率敏感性
summary: 原有效的 48 对中有 35 对在三档分辨率均同步抬升谷值和增宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-533
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角去料配对分辨率敏感性
dataset_scope: 520 原有效子集，128 全区带边位置，MPB 三档固定位置复算
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-533_202612201912
---

# 对角去料配对分辨率敏感性

在 128 网格找出的各自带边位置上，复核 160 和 192 网格。下表取每一对三档中最小的增宽与最小的谷抬升，再按起点平均，单位为归一化频率的百万分之一，区间为双侧 98.75%。

| 批次 | 最小增宽均值 | 最小谷抬升均值 | 三档均增宽 | 三档均抬谷 | 两项均满足 |
|---|---:|---:|---:|---:|---:|
| 494 | 68 [31, 107] | 87 [31, 147] | 16/17 | 14/17 | 14/17 |
| 511 | 76 [33, 131] | 82 [35, 133] | 24/31 | 22/31 | 21/31 |

四项区间下端均正，达到固定位置的子集判据。两批配对宽度差的平均极差为 30 和 35，两端各自宽度极差之和平均为 260 和 281。配对差受分辨率的影响较小，第二批仍有 6 对的宽度差符号变化。原三对未决不变，尚未在细网格重新搜索全区极值，不能替代 520 的单例误差检查。

[逐例](../../../runs/20261220/EXP-INV-533_202612201912/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-533_202612201912/verified.sha256)

[方案](../../../experiments/research/EXP-INV-533-对角去料配对分辨率敏感性.md) · [统计](../../../runs/20261220/EXP-INV-533_202612201912/metrics.json)
