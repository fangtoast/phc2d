---
title: EXP-INV-742 等界面调频机会与误选
summary: 界面模型与共边模型都找到了等界面候选中的全部调频达标机会。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-742
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 等界面调频机会与误选
dataset_scope: 1175 对请求按候选实算定义上限，固定十点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-742_202612210831
---

# 等界面调频机会与误选

强制二选一时，只有 46 对含有达标候选，其中 24 对两侧都达标。允许保留原样后，58 对含有达标候选，其中 10 对所有选项都达标。两类机会均只涉及 19 个晶胞。仅界面、共享斜率和分开斜率均达到这两个上限，原始场能各漏一对。

按 741 的共同开隙晶胞等权，强制选择时共享相对仅界面的正负贡献分别为 +5.91 和 −4.57，允许保留原样时为 +4.23 和 −2.81，单位为归一化频率的百万分之一。损失最大的单个晶胞各占负贡献的 28% 和 45%。保留全部配对。743 扩大到 4096 个组合，744 在固定三个位置的新干预中复查设计选择。

[逐例](../../../runs/20261221/EXP-INV-742_202612210831/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-742_202612210831/verified.sha256)

[方案](../../../experiments/research/EXP-INV-742-等界面调频机会与误选.md) · [统计](../../../runs/20261221/EXP-INV-742_202612210831/metrics.json)
