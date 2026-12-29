---
title: EXP-INV-484 形状学习与物理选址同预算对照
summary: 仅校正第三带的局部形状学习通过两项同预算宽度比较
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-484
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 形状学习与物理选址同预算对照
dataset_scope: 67 个共同起点，五步十三点选址与 287 点 FEM 评价
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-484_202612201611
---

# 形状学习与物理选址同预算对照

仅校正第三带的形状法平均有符号宽度 0.006683，对直接更新和两邻固定倍率的差分别为 +0.000156 和 +0.000085，双侧 98.75% 区间为 [0.000029, 0.000292]、[0.000003, 0.000176]。三个方法正宽数依次为 52、50、52。相对直接更新，新增 27610、37658、64229，失去 6297。与固定倍率的正宽集合相同。

相对直接更新，第三带峰平均降低 0.000518，第四带谷降低 0.000362，净差为正。双带形状法对直接更新和固定倍率的区间均跨零。仅第三带形状法仍有两例十三点假阳性。此处预算按测点与编辑数，未比较墙时。495 核验全区，后续需未参与方法探索的新批。

[逐例](../../../runs/20261220/EXP-INV-484_202612201611/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-484_202612201611/verified.sha256)

[方案](../../../experiments/research/EXP-INV-484-形状学习与物理选址同预算对照.md) · [统计](../../../runs/20261220/EXP-INV-484_202612201611/metrics.json)
