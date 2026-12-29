---
title: EXP-INV-600 两种学习选址的等面积组合干预
summary: 269260 原 427 点重搜出现 94 个正宽，602 补点后全部转负。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-600
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 两种学习选址的等面积组合干预
dataset_scope: 595 两个选例，269260 共 120 种、293503 共 12 种，427 点 FEM 重搜
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-600_202612210010
---

# 两种学习选址的等面积组合干预

[602 共同网格复核](EXP-INV-602-内部竞争峰的共同网格复算.md)已推翻 269260 的全部正宽，以下仅保留原 427 点结果。位置效应修订见 [603](EXP-INV-603-补峰前后的位置效应与组合预测.md)。

在 269260 上，最宽组合 39 的宽度为 +0.000810，高于分方向的 +0.000480 和邻居计数的 −0.000372。将增料从零基行列 (12,41) 换到 (37,14) 得到 119，宽度降至 −0.000363。第三带最高频率上升 0.001102，第四带最低频率下降 0.000072。相同换位的 40 种背景下，平均宽度差为 −0.000475，范围从 −0.001245 到 +0.000008。21 对换位中仅 4 对在所列背景下同号。

293503 的 12 种组合只有 3 种正宽，最宽组合 6 为 +0.000047，7 对换位均在各自背景同号。样本经过选择，接近零的符号对采样敏感。601 加密复核每组最宽及其最弱单步邻居，602 检查 269260 的内部竞争峰。

[全部组合](../../../runs/20261221/EXP-INV-600_202612210010/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-600_202612210010/verified.sha256)

[方案](../../../experiments/research/EXP-INV-600-两种学习选址的等面积组合干预.md) · [统计](../../../runs/20261221/EXP-INV-600_202612210010/metrics.json)
