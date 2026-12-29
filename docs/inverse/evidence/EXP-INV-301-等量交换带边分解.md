---
title: EXP-INV-301 等量交换带边分解
summary: 连续交换额外扩宽主要来自 B4 最低频率上移，第二步增益随前一步和对照方向变化。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-301
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等量交换带边分解
dataset_scope: 32 个起点、双目标和两档等量干预，四点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-301_202612200141
---

# 等量交换带边分解

相对连续单向修改，连续等量增减介质使末步带隙平均多扩宽 0.00280 和 0.00451（每步 32、64 像素）。其中 B4 最低频率分别多上移 0.00208 和 0.00406。两档连续交换分别有 59/64 和 56/64 个任务的上下带边同时向外移动。这里比较末步相对共同起点的绝对带宽变化，单位为归一化频率。

在 64 像素档，第一步交换后，第二步交换比单向修改平均多扩宽 0.00332。第一步单向修改后，这个差只剩 0.00011，交换仅赢 28/64 次。修改前的场响应判对其中 59/64 次优劣，但在第一步仅判对 57/64 次，低于总选交换的 62/64 次。

两组第二步单向对照中，增料分别占 41/64 和 16/64。下一步在每个状态补齐两种方向，检验差异是否仍在。四点结果不能确定全区带边。

[方案](../../../experiments/research/EXP-INV-301-等量交换带边分解.md) · [逐步分解](../../../runs/20261220/EXP-INV-301_202612200141/steps.csv) · [汇总](../../../runs/20261220/EXP-INV-301_202612200141/metrics.json)
