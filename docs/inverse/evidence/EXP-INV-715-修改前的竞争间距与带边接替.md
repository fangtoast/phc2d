---
title: EXP-INV-715 修改前的竞争间距与带边接替
summary: 第三带近竞争组换峰率为 27.22%，远组为 0.95%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-715
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 修改前的竞争间距与带边接替
dataset_scope: 384 个生成起点的 4608 次单独修改，原五峰五谷。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-715_202612210722
---

# 修改前的竞争间距与带边接替

第一第二峰间距不超过 0.0005 的 15 个起点换峰 49/180，其他 369 个起点 42/4428，差值的 97.5% 区间为 15.97 至 38.13 个百分点。第四带没有近竞争样本或换谷。固定主位置相对重选平均高估带宽 0.00001422，覆盖数 1724 比 1723。只支持固定点风险提示。

[逐例](../../../runs/20261221/EXP-INV-715_202612210722/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-715_202612210722/verified.sha256)

[方案](../../../experiments/research/EXP-INV-715-修改前的竞争间距与带边接替.md) · [统计](../../../runs/20261221/EXP-INV-715_202612210722/metrics.json)
