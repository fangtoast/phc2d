---
title: EXP-INV-730 调频修改量与选址交叉锁定
summary: 调频推荐有 140 处分歧，其中 118 处改变了增减介质的组数。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-730
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 调频修改量与选址交叉锁定
dataset_scope: 384 个生成起点，64 个共享噪声组。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-730_202612210803
---

# 调频修改量与选址交叉锁定

原始场能与局部几何校准在 384 个起点中选出 140 个不同组合。固定原始增减组数，仅替换位置评分时有 105 处改变。固定校准后的增减组数时有 109 处改变。将每个晶胞中同方向、同频带和同波矢的校准总量按原始响应分配，推荐与局部校准仍相差 100 处。

六种选择合计 833 个不同掩膜。731 补算缺少的 302 个，检验这些分歧对实际调频的影响。

[逐例](../../../runs/20261221/EXP-INV-730_202612210803/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-730_202612210803/verified.sha256)

[方案](../../../experiments/research/EXP-INV-730-调频修改量与选址交叉锁定.md) · [统计](../../../runs/20261221/EXP-INV-730_202612210803/metrics.json)
