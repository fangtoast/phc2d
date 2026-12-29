---
title: EXP-INV-537 独立闭环四策略全区复核
summary: 75 个独立起点中 74 个共同通过数值门，四策略均有 54 个正宽。完整交互相对禁止对角去料的区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-537
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 独立闭环四策略全区复核
dataset_scope: 531 全部 75 个起点、300 个终点、188 个不同掩膜，B3–B4 TE 全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-537_202612201930
---

# 独立闭环四策略全区复核

全部 188 个掩膜完成计算，101974 的四个分支共用同一掩膜，分辨率误差为 0.00050309，超过 0.0005，保留未决。其余 74 个起点四策略各有 54 个名义正宽，和 531 FEM 的开隙符号全部一致。禁止、完整、关闭、仅对角四组的保守正宽数分别为 51、52、52、51。

| 比较 | 平均宽度差 | 双侧 98.75% 区间 | 胜 / 负 |
|---|---:|---:|---:|
| 完整相对禁止 | 37.9 | [−22.4, 121.3] | 32 / 29 |
| 完整相对关闭 | 162.8 | [71.2, 275.6] | 47 / 20 |
| 完整相对仅对角 | 66.3 | [6.5, 150.6] | 32 / 21 |
| 仅对角相对禁止 | −28.4 | [−65.0, −3.8] | 4 / 11 |

单位为归一化频率的百万分之一，按起点配对自举两万次。完整相对关闭时第四带谷平均抬升 200.6，第三带峰也上移 37.8。完整方法相对禁止组的优势不确定，且缺一个共同有效起点，未通过预设总体判据。547 另查固定带边位置的网格敏感性，保留本次结论。

[逐例](../../../runs/20261220/EXP-INV-537_202612201930/design.csv) · [核验](../../../runs/20261220/EXP-INV-537_202612201930/design.sha256)

[方案](../../../experiments/research/EXP-INV-537-独立闭环四策略全区复核.md) · [统计](../../../runs/20261220/EXP-INV-537_202612201930/metrics.json)
