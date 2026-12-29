---
title: EXP-INV-416 带边邻域调频全区复核
summary: 固定邻域在四例均覆盖目标，修复十八号，移动邻域丢失十一号
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-416
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 带边邻域调频全区复核
dataset_scope: 四个开发起点，0.49 目标，六个新终点与四个已知终点的 MPB 全区采样
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-416_202612201031
---

# 带边邻域调频全区复核

目标归一化频率 0.49。三法的 12 项均通过数值门槛，四点法、固定邻域、移动邻域分别有 3、4、3 项裕量大于采样与分辨率误差之和。18 号固定和移动产生同一结构，移动法没有通过严格胜出条件。

| 起点 | 四点选址后全区裕量 | 固定邻域 | 移动邻域 |
|---|---:|---:|---:|
| 2 | 3459 | 6510 | 6510 |
| 11 | 1150 | 5663 | −331 |
| 18 | −3703 | 304 | 304 |
| 19 | 1484 | 5222 | 3924 |

表中单位为归一化频率的百万分之一。18 号旧终点在同一 MPB 频谱上仅看四点得到 +6422，计入区内峰后第三带最高频率达 0.493703。邻域法将上下带边调整到 0.489317 与 0.490304，限制侧改为第四带，正裕量超过误差和 75。两带边仍处于区内，不能用四点判断修复。与 [417](EXP-INV-417-十八号增减料与区内峰谷.md) 未平移频率的有限元结果一致。

11 号移动法四点裕量 +4197，全区第三带在 (0.255,−0.005) 达 0.490331，裕量变负，误差和 307。固定法两侧均在四点。后续应在未经这些结果选取的起点比较固定邻域与四点选址，四例不足以推断总体优势。

[逐项](../../../runs/20261220/EXP-INV-416_202612201031/design.csv) · [同谱极值](../../../runs/20261220/EXP-INV-416_202612201031/edges.csv) · [核验](../../../runs/20261220/EXP-INV-416_202612201031/edges.sha256)

[方案](../../../experiments/research/EXP-INV-416-带边邻域调频全区复核.md) · [统计](../../../runs/20261220/EXP-INV-416_202612201031/metrics.json)
