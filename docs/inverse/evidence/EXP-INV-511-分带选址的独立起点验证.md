---
title: EXP-INV-511 分带选址的独立起点验证
summary: 交互校正通过五项独立起点 FEM 对照，相对第三带形状校正的增宽主要来自第四带谷。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-511
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 分带选址的独立起点验证
dataset_scope: B3–B4 TE，497 的全部 99 个独立起点，五步后 287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-511_202612201714
---

# 分带选址的独立起点验证

交互校正在 99 例中得到 79 个正宽，相对直接更新平均增宽 0.000452，81 例增宽，18 例变窄。相对只校正第三带、两邻倍率、分带校正和关闭交互分别增宽 0.000285、0.000396、0.000210 和 0.000233。五项配对 99.375% 区间下端均为正且正宽数不减，达到预设判据。单独分带校正相对第三带校正丢失 20788，平均增宽区间跨零，未通过。

相对第三带校正，交互使第三带峰平均降低 0.000025，第四带谷平均升高 0.000261，后者贡献净增宽的约 91%。相对直接更新，第四带谷仍平均降低 0.000072。这支持交互减少谷值损失的解释，不能据此认定普遍抬高谷值。

与第三带校正同为 79 个正宽，但新增 78995，丢失 20788。交互下两者分别为 +0.000035 和 −0.000084。59410 从 +0.000002 增至 +0.000449。需在 516 中检查全区带边和数值误差。此前 494 未通过所有对照，仍需解释批次差异。

[逐例](../../../runs/20261220/EXP-INV-511_202612201714/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-511_202612201714/verified.sha256)

[方案](../../../experiments/research/EXP-INV-511-分带选址的独立起点验证.md) · [统计](../../../runs/20261220/EXP-INV-511_202612201714/metrics.json)
