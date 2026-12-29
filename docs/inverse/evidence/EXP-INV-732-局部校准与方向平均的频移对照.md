---
title: EXP-INV-732 局部校准与方向平均的频移对照
summary: 同方向平均校准降低单次修改的频移误差，逐位置校准未显示额外优势。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-732
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 局部校准与方向平均的频移对照
dataset_scope: 384 个起点的 4608 次单组修改，同一批峰谷位置的有限元对照。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-732_202612210805
---

# 局部校准与方向平均的频移对照

按归一化频率的百万分之一计，原始场能、晶胞内同方向平均校准和逐位置校准的中心频移平均绝对误差依次为 223.02、124.48、124.32，带宽变化误差为 324.82、198.21、200.14。

按 64 个共享噪声组重抽，同方向平均校准相对原始场能的两项改善区间为 [90.94,106.11] 和 [113.10,139.44]。逐位置校准相对平均校准的两项区间均跨零。平均校准仍使用当前晶胞的几何信息，733 检查移除这部分信息后的表现。组合设计效果另由 731 判断。

[逐例](../../../runs/20261221/EXP-INV-732_202612210805/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-732_202612210805/verified.sha256)

[方案](../../../experiments/research/EXP-INV-732-局部校准与方向平均的频移对照.md) · [统计](../../../runs/20261221/EXP-INV-732_202612210805/metrics.json)
