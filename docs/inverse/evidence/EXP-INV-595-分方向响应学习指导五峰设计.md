---
title: EXP-INV-595 分方向响应学习指导五峰设计
summary: 分方向学习在 75 个已见起点上得到 26 个 FEM 正宽，相对原场和旧形状未证实平均增宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-595
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 分方向响应学习指导五峰设计
dataset_scope: 75 个已参与诊断的 B3–B4 起点，四种学习表各自优化 16 对等面积交换
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-595_202612202352
---

# 分方向响应学习指导五峰设计

原场、旧形状、整带缩放、分增去、邻居计数、分方向在 427 点重搜的正宽数为 25、25、25、24、26、26。分方向减原场、旧形状、邻居计数的平均宽度差分别为 +5、−11、+271，配对 98.33% 区间分别为 [−141,154]、[−135,116]、[163,392]，单位为归一化频率百万分之一。只有最后一项排除零，整组不通过。

相对 589 四臂并集，分方向新找到 269260，宽度约 0.000480。邻居计数新找到 293503，宽度仅约 0.000028。[602](EXP-INV-602-内部竞争峰的共同网格复算.md) 补点后 269260 分方向终点变为负宽。598 另用 MPB 复核两例的两种设计。已知预留组参与了诊断，不能用来估计新起点上的学习优势。

[逐例](../../../runs/20261220/EXP-INV-595_202612202352/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-595_202612202352/verified.sha256)

[方案](../../../experiments/research/EXP-INV-595-分方向响应学习指导五峰设计.md) · [统计](../../../runs/20261220/EXP-INV-595_202612202352/metrics.json)
