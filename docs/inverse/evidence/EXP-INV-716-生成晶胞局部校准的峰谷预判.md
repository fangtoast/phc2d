---
title: EXP-INV-716 生成晶胞局部校准的峰谷预判
summary: 局部校准降低第三带接替幅度误差，第四带无接替。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-716
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 生成晶胞局部校准的峰谷预判
dataset_scope: 384 个生成起点，4608 次修改。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-716_202612210729
---

# 生成晶胞局部校准的峰谷预判

不更新、原场能、几何校准的第三带接替幅度平均绝对误差分别为 14.22、8.12、5.03 个归一化频率百万分之一。91 次换峰中校准使误报从 22 降至 8，漏报从 5 增至 6。超过 0.0005 的 38 次中检出从 35 降到 32。需用实际设计检验取舍。

[逐例](../../../runs/20261221/EXP-INV-716_202612210729/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-716_202612210729/verified.sha256)

[方案](../../../experiments/research/EXP-INV-716-生成晶胞局部校准的峰谷预判.md) · [统计](../../../runs/20261221/EXP-INV-716_202612210729/metrics.json)
