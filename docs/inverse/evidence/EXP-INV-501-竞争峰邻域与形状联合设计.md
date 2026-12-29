---
title: EXP-INV-501 竞争峰邻域与形状联合设计
summary: 替换重复波矢后两种策略均为三十例正宽，形状校正没有稳定胜过同点原场。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-501
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 竞争峰邻域与形状联合设计
dataset_scope: 30 个中途有等价查询点的 B3–B4 TE 开发起点，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-501_202612201644
---

# 竞争峰邻域与形状联合设计

分散补点配形状、竞争峰补点配形状、竞争峰补点配原场、原查询配形状的正宽数依次为 29、30、30、28。竞争峰补点配形状相对原查询平均增宽 162，配对 98.33% 区间 [0.85, 411]，单位为归一化频率的百万分之一。相对分散补点和同点原场的区间均跨零，未通过三项比较。

6297 和 87801 从 −161 和 −44 转为 +1994 和 +1665。同点原场也得到 +2126 和 +1538。应优先验证补点在独立结构上的作用。首版核验器在三分支数据目录加载两分支基线时维度不符，改用基线原目录初始化后按本批输入重放全部动作，求解结果未变。

[逐例](../../../runs/20261220/EXP-INV-501_202612201644/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-501_202612201644/verified.sha256)

[方案](../../../experiments/research/EXP-INV-501-竞争峰邻域与形状联合设计.md) · [统计](../../../runs/20261220/EXP-INV-501_202612201644/metrics.json)
