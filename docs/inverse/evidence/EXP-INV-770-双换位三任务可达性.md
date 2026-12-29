---
title: EXP-INV-770 双换位三任务可达性
summary: 120 个开发起点中，双换位能使开隙数从 36 增至 39，两个指定频率的调频和覆盖均无可达候选。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-770
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 双换位三任务可达性
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，14 点有限元开发回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-770_202612211004
---

# 双换位三任务可达性

逐点方向修正相对逐点线性使平均相对带宽增加 0.00133 个百分点，配对区间为 0.00018 至 0.00295 个百分点。四种选择法开隙数相同。方向修正从原峰谷推广到逐点，扩隙选择没有变化。

每个起点分别按 0.44、0.49 评价。包括保留原样在内，允许的所有候选均未达到调频或指定频率覆盖要求。共同开隙的 78 个请求上，方向修正相对线性的中心误差平均下降 0.00000423，区间跨零。下一步由 769 在定向生成起点上检验。

[逐例](../../../runs/20261221/EXP-INV-770_202612211004/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-770_202612211004/verified.sha256)

[方案](../../../experiments/research/EXP-INV-770-双换位三任务可达性.md) · [统计](../../../runs/20261221/EXP-INV-770_202612211004/metrics.json)
