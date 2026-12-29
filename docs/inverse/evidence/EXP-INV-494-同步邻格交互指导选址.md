---
title: EXP-INV-494 同步邻格交互指导选址
summary: 交互策略对直接更新平均增宽 0.000332，但未稳定胜过分带形状。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-494
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 同步邻格交互指导选址
dataset_scope: 67 个 B3–B4 TE 开发起点，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-494_202612201633
---

# 同步邻格交互指导选址

分带、加入交互、拟合后关闭交互三项正宽均为 53，直接更新为 50。相对直接更新，交互在 54 例增宽、13 例变窄。第三带峰平均降低 443，第四带谷降低 111，净增 332，98.33% 区间 [161, 501]，单位为归一化频率的百万分之一。

交互相对关闭交互增宽 152，区间 [61, 255]。相对独立拟合的分带形状仅增宽 84，区间 [−44, 192]。预设三项同时通过的条件未满足。对直接更新新增 27610、37658、64229、87801，失去 6297。64229 仅为 +0.000013，需全区核验。下一步与单格第三带方法配对比较。

[逐例](../../../runs/20261220/EXP-INV-494_202612201633/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-494_202612201633/verified.sha256)

[方案](../../../experiments/research/EXP-INV-494-同步邻格交互指导选址.md) · [统计](../../../runs/20261220/EXP-INV-494_202612201633/metrics.json)
