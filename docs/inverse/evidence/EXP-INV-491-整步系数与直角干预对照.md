---
title: EXP-INV-491 整步系数与直角干预对照
summary: 整步系数再现直角侧格的平均变化方向，但第四带单格误差增大
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-491
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 整步系数与直角干预对照
dataset_scope: 第二批 63 组直角的四种背景，固定两带各自波矢
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-491_202612201629
---

# 整步系数与直角干预对照

按两侧皆空、补一侧取平均、两侧均补的顺序，整步形状系数为 0.639、1.282、1.388。第三带单格实测归一化频降均值为 1.130、1.259、1.392，第四带为 0.940、1.063、1.206。两条带在两次过渡中均有 63/63 组平均响应增加，但拟合系数高估了第一步的变化。

相对邻接，第三带频降平均绝对误差从 64.16 降至 43.28，第四带从 18.14 升至 24.34，单位为归一化频率的百万分之一。差值的 97.5% 区间分别为 [−31.97, −8.85] 和 [0.77, 11.67]。不能把整步系数当作单格物理常数。

[逐例](../../../runs/20261220/EXP-INV-491_202612201629/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-491_202612201629/verified.sha256)

[方案](../../../experiments/research/EXP-INV-491-整步系数与直角干预对照.md) · [统计](../../../runs/20261220/EXP-INV-491_202612201629/metrics.json)
