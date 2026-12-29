---
title: EXP-INV-855 首锚点等界面响应与步长
summary: 首锚点处，方向法降低四种位置频移差的平均绝对误差，但对跨步长变化未显示稳定优势。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-855
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 首锚点等界面响应与步长
dataset_scope: 842 开发组 360 起点，192 有限元全区细化。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-855_202612212212
---

# 首锚点等界面响应与步长

比较等面积、等界面总长的两种位置。每行 360 对，误差及选址损失单位为归一化频率百万分之一。损失只统计两个位置均开隙时，所选方案相对较优位置增加的中心绝对误差。

| 修改 | 总量误差 | 方向误差 | 共同开隙 | 总量损失 | 方向损失 |
|---|---:|---:|---:|---:|---:|
| 增加四点 | 280.19 | 68.52 | 243 | 7.56 | 5.62 |
| 增加二十四点 | 280.74 | 66.49 | 225 | 14.12 | 6.92 |
| 移除四点 | 92.33 | 57.42 | 235 | 2.15 | 5.38 |
| 移除二十四点 | 91.91 | 54.51 | 236 | 1.65 | 4.82 |

四行误差减少的校正区间下界均为正，频移符号判断正确率却都下降。移除二十四点时由 93.61% 降至 85.28%。两种步长之间位置效应变化的误差减少区间，增加为 [−0.90, 2.33]，移除为 [−1.92, 0.31]。位置效应估计改善不能直接推出选址改善，后续用 854 新组检验。

复用 1504 份已有频谱，新增 1376 个求解，16 个作业全部完成，合计 284.20 核时。

[逐例](../../../runs/20261221/EXP-INV-855_202612212212/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-855_202612212212/verified.sha256)

[方案](../../../experiments/research/EXP-INV-855-首锚点等界面响应与步长.md) · [统计](../../../runs/20261221/EXP-INV-855_202612212212/metrics.json)
