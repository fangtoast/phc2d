---
title: EXP-INV-755 双换位接触方向与带边误差
summary: 仅新增介质相邻时，线性叠加对频宽的高估比同起点无接触换位更大。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-755
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 双换位接触方向与带边误差
dataset_scope: 702 全 2514 个双换位，192 FEM 14 点。频率差以归一化频率的百万分之一表示。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-755_202612210914
---

# 双换位接触方向与带边误差

仅新增接触的 134 对来自 64 个起点。以实算减线性预测，再减同起点无接触均值，频宽差为 −61.74，98.75% 区间 [−85.52,−30.89]。上带边贡献 −65.23，下带边贡献 +3.48。保持线性预测的极值位置时为 −57.21，重新取极值另损失 4.54。

仅移除接触的 103 对来自 66 个起点，均值 −26.90，区间 [−52.94,3.82]。异向与混合接触分别只有 16 和 9 个起点。三类均未通过预设条件。不同换位本身的频移可能有差异，756 将同一组四次换位重新配对。

[逐例](../../../runs/20261221/EXP-INV-755_202612210914/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-755_202612210914/verified.sha256)

[方案](../../../experiments/research/EXP-INV-755-双换位接触方向与带边误差.md) · [统计](../../../runs/20261221/EXP-INV-755_202612210914/metrics.json)
