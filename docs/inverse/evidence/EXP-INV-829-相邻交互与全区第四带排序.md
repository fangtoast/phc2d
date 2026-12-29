---
title: EXP-INV-829 相邻交互与全区第四带排序
summary: 双点判断在两组全区对照中分别只错 1 和 2 次，原谷与全区排序没有反转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-829
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 相邻交互与全区第四带排序
dataset_scope: 819 与 828 相同的 360 个起点和三种增介质方案。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-829_202612211450
---

# 相邻交互与全区第四带排序

以改后全区第四带谷为准，等接触的单点和双点错序分别为 151 和 1 次，等界面为 128 和 2 次。平均损失降幅分别为 26.92 和 18.52 个归一化频率百万分之一，两个区间下界均为正。

全部方案的全区谷值与固定点值一致，这项核验没有提供谷位置改变后的证据。额外双点求解能否集中在少数分歧上见 831。

[逐例](../../../runs/20261221/EXP-INV-829_202612211450/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-829_202612211450/verified.sha256)

[方案](../../../experiments/research/EXP-INV-829-相邻交互与全区第四带排序.md) · [统计](../../../runs/20261221/EXP-INV-829_202612211450/metrics.json)
