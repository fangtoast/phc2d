---
title: EXP-INV-620 六种路径交叉补峰
summary: 六种路径交叉补峰后正宽名单均未改变，方向法保留了逐点联合相对起点平均增宽的 86.2%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-620
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 六种路径交叉补峰
dataset_scope: 615 与 619 的 74 个共同起点，六臂 192 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-620_202612210159
---

# 六种路径交叉补峰

五峰起点、逐点单峰、逐点联合、比例、几何和方向模型的正宽数为 25、22、29、29、29、29。后四者对应同一批 29 个起点。补峰后 205264 的比例和几何路径进一步各损失约 7×10⁻⁶，仍为正宽。

方向法相对起点平均增加 0.000687，逐点联合增加 0.000796。两者比值只描述本组平均增益。方向法相对逐点联合 15 胜 55 负 4 平，平均少 0.000109，配对 95% 区间 [−0.000141,−0.000078]。相对逐点单峰和几何法的平均差分别为 0.000611 和 0.000028，后者区间跨零。下一步检验只复算部分边界能否缩小与逐点联合的差距。

[补点前后](../../../runs/20261221/EXP-INV-620_202612210159/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-620_202612210159/verified.sha256)

[方案](../../../experiments/research/EXP-INV-620-六种路径交叉补峰.md) · [统计](../../../runs/20261221/EXP-INV-620_202612210159/metrics.json)
