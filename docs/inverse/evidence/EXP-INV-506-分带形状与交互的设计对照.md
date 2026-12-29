---
title: EXP-INV-506 分带形状与交互的设计对照
summary: 两种分带策略均胜过单格第三带校正，新增正宽均来自 87801，交互优势未独立成立。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-506
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 分带形状与交互的设计对照
dataset_scope: 67 个 B3–B4 TE 共用开发起点，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-506_202612201656
---

# 分带形状与交互的设计对照

单格第三带、整步共用、分带、分带加交互的正宽依次为 52、52、53、53，十三点假阳性为 2、1、1、1。相对单格第三带，后三者平均增宽及 99% 区间分别为 −12 [−138, 101]、93 [2, 183]、176 [40, 318]，单位为归一化频率的百万分之一。分带对共用、加交互对分带的区间均含零。

两种分带策略相对单格校正均只新增 87801，无正宽损失。加交互时第四带谷平均升高 252，第三带峰也升高 76，净增宽来自第四带。87801 从 −44 变为 +887，6297 仍为 −69。优先复核 87801 的全区峰谷，再在独立起点检验分带收益。该比较不证明交互必要。

[逐例](../../../runs/20261220/EXP-INV-506_202612201656/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-506_202612201656/verified.sha256)

[方案](../../../experiments/research/EXP-INV-506-分带形状与交互的设计对照.md) · [统计](../../../runs/20261220/EXP-INV-506_202612201656/metrics.json)
