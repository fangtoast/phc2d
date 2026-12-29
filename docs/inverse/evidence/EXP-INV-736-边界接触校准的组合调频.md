---
title: EXP-INV-736 边界接触校准的组合调频
summary: 接触模型调频达标 71 个，优于原始场能，尚未确认接触特征的独立增益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-736
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 边界接触校准的组合调频
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，384 个已见起点的有限元组合调频。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-736_202612210816
---

# 边界接触校准的组合调频

原始场能、按方向和带号拟合、加入幅值和目标、加入内部共边、再加入外接介质、局部几何表分别有 48、66、68、63、71、70 个调频达标。完整接触模型与原场能共同开隙 274 个，中心绝对误差平均下降 155.74 个归一化频率百万分之一，99.1667% 区间 [89.36,227.97]。

其余五项比较均未通过。完整接触模型对幅值模型新增达标 9 个，失去 6 个，平均误差反而增加 2.83。对局部表新增 9 个，失去 8 个，开隙从 277 降至 276。下一步用固定其他位置的配对干预分辨接触效应，保留简单比例对照。

[逐例](../../../runs/20261221/EXP-INV-736_202612210816/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-736_202612210816/verified.sha256)

[方案](../../../experiments/research/EXP-INV-736-边界接触校准的组合调频.md) · [统计](../../../runs/20261221/EXP-INV-736_202612210816/metrics.json)
