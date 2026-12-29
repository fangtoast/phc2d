---
title: EXP-INV-870 近邻交互临界换峰加密
summary: 246 号三档修改均可由单点位置差翻转 X 与 Γ 的排序，交互差放大了翻转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-870
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 近邻交互临界换峰加密
dataset_scope: 246 号增加介质的 16、20、24 点背景，18 个掩膜，两个波矢
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-870_202612220321
---

# 近邻交互临界换峰加密

用 X 减 Γ 的第三带频率表示峰差。下表为 896 网格，单位为归一化频率的百万分之一。扣除交互差后的峰差等于远位峰差加单点位置差。

| 点数 | 远位 | 单点位置差 | 扣除交互差后 | 交互差 | 近位 |
|---|---:|---:|---:|---:|---:|
| 16 | 142.22 | −710.57 | −568.35 | −981.97 | −1550.32 |
| 20 | 623.28 | −707.72 | −84.44 | −979.12 | −1063.56 |
| 24 | 651.56 | −708.71 | −57.15 | −981.27 | −1038.42 |

24 点时扣除交互差后的峰差在 320 网格为正 61.62，至 512 网格转负。640、768、896 三档均为负，最后的绝对值超过末两档变化的两倍。20 点也通过相同判据。此前低分辨率不足以判定交互是否必要。这里只复核原先两峰，不判定新网格全区最大值。

首次运行在最高网格超出分配内存，改用 18 个并行进程后全量通过。两次共分配 4.10 核时。后续用同方向、同幅度对照检验位置对设计的作用。

[逐例](../../../runs/20261222/EXP-INV-870_202612220321/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-870_202612220321/verified.sha256)

[方案](../../../experiments/research/EXP-INV-870-近邻交互临界换峰加密.md) · [统计](../../../runs/20261222/EXP-INV-870_202612220321/metrics.json)
