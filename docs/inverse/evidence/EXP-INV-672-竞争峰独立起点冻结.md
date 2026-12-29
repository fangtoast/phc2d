---
title: EXP-INV-672 竞争峰独立起点冻结
summary: 新批四点粗筛入选 123 组，去重保留 120 组，全部进入全区计算。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-672
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 竞争峰独立起点冻结
dataset_scope: 正方晶格 B3–B4 TE 1/8.9，连续 196608 个新随机场。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-672_202612210535
---

# 竞争峰独立起点冻结

从种子 214001441792 起生成 196608 个随机场，64 FEM 四点初筛后有 123 组满足临界条件。与历史参考及同批较早候选按周期平移、旋转、镜像检查，排除三组近重复，保留 120 组，通过预设规模检查。M9 用 128 核运行 286 秒，约 10.17 核时。

这些起点来自相同分布的新种子。后续保留全部 120 组，按方案比较双窗口末轮与十二点、等额首轮两个对照。此处只确认起点与模型冻结，开隙和方法收益由后续全区及独立求解判定。

[起点清单](../../../runs/20261221/EXP-INV-672_202612210535/ids.csv) · [核验](../../../runs/20261221/EXP-INV-672_202612210535/verified.sha256)

[方案](../../../experiments/research/EXP-INV-672-竞争峰独立起点冻结.md) · [统计](../../../runs/20261221/EXP-INV-672_202612210535/metrics.json)
