---
title: EXP-INV-568 补峰重排的全区检验
summary: 原样补峰在全区仍优于原学习，但六组均只打开三个带隙，未通过全部对照
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-568
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 补峰重排的全区检验
dataset_scope: B3–B4 TE，76 个复用起点，六种策略选中终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-568_202612202149
---

# 补峰重排的全区检验

补算 25 个不同终点后，双峰学习在 367 点全区 FEM 上比原学习平均增加 34.6 个归一化频率百万分之一。六组名义正宽数均为 3/76。相对每个起点六组所选终点中的最佳宽度，原学习平均损失 66.5，补峰后为 31.9。该参照只覆盖被选中的修改。

| 对照 | 双峰学习平均增益 | 配对 98.75% 区间 |
|---|---:|---:|
| 原学习 | 34.6 | 7.1 至 69.5 |
| 双峰形状 | 39.1 | −30.1 至 88.1 |
| 双峰 493 | 19.9 | −7.3 至 45.7 |
| 双峰避让 | 39.2 | 14.5 至 67.0 |

每组有 2 至 3 个终点在原样补峰位置发现比全区采样更高的峰。纳入该位置后，相对双峰形状的区间变为正，相对双峰 493 的区间仍跨零。两种口径均未通过全部对照。只换峰与双峰的选择一致。

本批开发复核支持改进原样峰定位。下一步在新起点冻结峰定位流程，对所有方法提供相同测点和预算，检验学习在峰定位之外能否独立提升开隙数和带宽。

[逐例](../../../runs/20261220/EXP-INV-568_202612202149/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-568_202612202149/verified.sha256)

[方案](../../../experiments/research/EXP-INV-568-补峰重排的全区检验.md) · [统计](../../../runs/20261220/EXP-INV-568_202612202149/metrics.json)
