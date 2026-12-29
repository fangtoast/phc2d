---
title: EXP-INV-727 生成三任务跨求解器统一验证
summary: MPB 独立复算支持几何校准的调频收益，扩隙和指定频率覆盖的额外收益未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-727
evidence_level: physical_validation
evidence_date: 2026-12-21
evidence_scope: 生成三任务跨求解器统一验证
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，384 个已见生成起点的跨求解器验证。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-727_202612210754
---

# 生成三任务跨求解器统一验证

六种方法与原目标逐一匹配，核验 1662 个不同晶胞，共 14970 个求解阶段及 3548013 条波矢记录。分配 1692.38 核时。三任务共同有效起点分别为 376、372、376。排除者中，多峰谷和几何校准选择不同的分别为 5、9、4 个。

调频时，几何校准相对多峰谷场能在 266 对共同开隙上降低平均中心绝对误差 113.68 个归一化频率百万分之一，99.5833% 区间 [40.14,197.90]，达标 49 到 62。收紧带边后共同开隙 263 对，降幅 115.00，区间 [40.64,201.15]，达标 48 到 62。使用实算单组频移的逐点相加法名义达标 72 个，输入成本不同。

名义扩隙开隙数均为 286，覆盖数由 190 到 191，保守覆盖数均为 186。这两项校准收益区间均跨零。逐点相加相对原样三项均通过，相对直接带边相加仅扩隙通过。多峰谷场能相对原主峰谷通过扩隙与调频。776 复核两种求解器间的达标分歧。

[逐例](../../../runs/20261221/EXP-INV-727_202612210754/design.csv) · [核验](../../../runs/20261221/EXP-INV-727_202612210754/design.sha256)

[方案](../../../experiments/research/EXP-INV-727-生成三任务跨求解器统一验证.md) · [统计](../../../runs/20261221/EXP-INV-727_202612210754/metrics.json)
