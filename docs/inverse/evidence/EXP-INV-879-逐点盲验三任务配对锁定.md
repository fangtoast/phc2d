---
title: EXP-INV-879 逐点盲验三任务配对锁定
summary: 三任务锁定 2767 个不同修改掩膜，另保留 348 个原样。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-879
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 逐点盲验三任务配对锁定
dataset_scope: 58 组，逐点、总场、旧方法、同方向同幅总场各有三个推荐。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-879_202612220806
---

# 逐点盲验三任务配对锁定

旧组逐数组复现 862 和 863。新组前三种方法共 2417 个不同修改，同幅对照追加 350 个。各任务的逐点路径均能完成六档推荐。与同幅总场选择相同的计数依次为 0、1、0。未用修改后频率筛选。

[逐例](../../../runs/20261222/EXP-INV-879_202612220806/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-879_202612220806/verified.sha256)

[方案](../../../experiments/research/EXP-INV-879-逐点盲验三任务配对锁定.md) · [统计](../../../runs/20261222/EXP-INV-879_202612220806/metrics.json)
