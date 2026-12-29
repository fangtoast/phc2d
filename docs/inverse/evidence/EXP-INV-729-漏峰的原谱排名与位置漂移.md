---
title: EXP-INV-729 漏峰的原谱排名与位置漂移
summary: 四个漏峰位移约 0.008 至 0.009，补测池内新峰的原谱排名为 12 至 20。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-729
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 漏峰的原谱排名与位置漂移
dataset_scope: 120 组全换位终点，按原谱排序事后回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-729_202612210757
---

# 漏峰的原谱排名与位置漂移

补测 0、1、2、4、8、16、32 点时带宽误差超过 0.0005 的组数为 4、2、2、2、1、1、0。486928、553008、558243、574682 分别需要 1、1、20、6 个补点才降到阈值内。558243 对应候选原本落后 0.002279。四例均应优先考察近峰移动方向。回放使用密集原谱，不能直接说明低成本收益。

[逐例](../../../runs/20261221/EXP-INV-729_202612210757/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-729_202612210757/verified.sha256)

[方案](../../../experiments/research/EXP-INV-729-漏峰的原谱排名与位置漂移.md) · [统计](../../../runs/20261221/EXP-INV-729_202612210757/metrics.json)
