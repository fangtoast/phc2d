---
title: EXP-INV-347 六步调频终点全区复核
summary: 137 个终点完成 MPB，5 个未决。28 个完整起点上连续优于重启，未确认三圈独立增益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-347
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 六步调频终点全区复核
dataset_scope: 346 的 137 个终点，四种方法双目标全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-347_202612200519
---

# 六步调频终点全区复核

[346](EXP-INV-346-六步调频与重启对照.md) 的 32 个起点中有 28 个的八项终点全部通过数值检查。该子集三圈连续比重启多命中 12/56，差 21.43 个百分点，97.5% 配对区间 [10.71, 32.14]。平均裕量提高 0.026516，区间 [0.021792, 0.031694]。按预设条件，缺少四个完整起点，整体判据未通过。

| 策略 | 四点命中 | 全区确认命中 | 未决 | 裕量超过误差和 |
|---|---:|---:|---:|---:|
| 三圈连续 | 25 | 24 | 5 | 24 |
| 一圈连续 | 24 | 23 | 5 | 23 |
| 仅能量连续 | 25 | 23 | 1 | 23 |
| 三圈重启 | 12 | 12 | 2 | 11 |

各行均为 64 个请求。仅能量有一个四点命中被全区推翻。共同子集三圈比仅能量和一圈各多命中一个请求，平均裕量分别低 0.000539 和 0.000864，未证实三圈独立收益。

M9 作业 8838178 的九个分片完成。WSL 核对 137 个不同终点、1258 个阶段和 292589 个波矢条目。5 个终点影响 13 项判定，其中 4 个采样误差超限、1 个分辨率误差超限。下一步分开补查，保持 0.0005 阈值和原选择。

[方案](../../../experiments/research/EXP-INV-347-六步调频终点全区复核.md) · [指标](../../../runs/20261220/EXP-INV-347_202612200519/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-347_202612200519/cases.csv) · [核验](../../../runs/20261220/EXP-INV-347_202612200519/design.sha256)
