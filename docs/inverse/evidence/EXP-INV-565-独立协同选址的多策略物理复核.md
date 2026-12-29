---
title: EXP-INV-565 独立协同选址的多策略物理复核
summary: 独立 MPB 上学习选址优于原样，未稳定超过四种选址对照
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-565
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 独立协同选址的多策略物理复核
dataset_scope: 76 个起点、六组共 205 个不同掩膜，73 个起点共同有效
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-565_202612202141
---

# 独立协同选址的多策略物理复核

六组数值条件均通过的 73 个起点中，学习修正相对原样平均增加 961.4 个归一化频率百万分之一，配对 99% 区间为 766.9 至 1154.8。42 个起点的改善超过双方误差和。相对形状、493、避开接触及类别平均的增益分别为 26.6、3.9、13.6、4.2，区间均跨零，均无单例正增益超过双方误差和。

| 方法 | 名义正宽 | 保守正宽 |
|---|---:|---:|
| 原样 | 0 | 0 |
| 形状 | 2 | 1 |
| 493 | 3 | 3 |
| 学习 | 3 | 3 |
| 避让 | 3 | 3 |
| 类别平均 | 3 | 2 |

214000924425、214000991144、214001000171 有策略未通过数值门，保留未决。整组优势未通过。此处 73 个共同有效起点按数值有效性筛选，和 569 的 73 个困难起点定义不同。下一步在同一原样上检查扩大修改后是否有保守新开隙。

[逐例](../../../runs/20261220/EXP-INV-565_202612202141/design.csv) · [核验](../../../runs/20261220/EXP-INV-565_202612202141/design.sha256)

[方案](../../../experiments/research/EXP-INV-565-独立协同选址的多策略物理复核.md) · [统计](../../../runs/20261220/EXP-INV-565_202612202141/metrics.json)
