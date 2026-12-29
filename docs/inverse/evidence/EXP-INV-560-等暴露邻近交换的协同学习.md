---
title: EXP-INV-560 等暴露邻近交换的协同学习
summary: 相邻交换在 75 个开发起点中仅赢 17 次，平均损失主要来自第四带。学习修正已冻结。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-560
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等暴露邻近交换的协同学习
dataset_scope: 528 的 75 个开发起点，四个交换及六个两两组合，原样固定波矢
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-560_202612202129
---

# 等暴露邻近交换的协同学习

相邻组合相对分散组合平均少增宽 108.5 个归一化频率百万分之一。其中第三带贡献 −2.7，第四带贡献 −105.8。各起点分散位置间隔均至少四格。两类组合对四个单次交换的平均权重相同，因此组间差异无法用单次增益不同来解释。

在拟合数据中，联合增益平均绝对误差由零修正的 63.2 和 493 修正的 43.6 降至 18.1。六选一相对最优组合的平均损失依次为 79.2、31.5、11.8。以上为训练表现。561 复用冻结系数在新起点检验，563 另与直接避开接触及类别均值比较。

[配对](../../../runs/20261220/EXP-INV-560_202612202129/contrast.csv) · [冻结系数](../../../runs/20261220/EXP-INV-560_202612202129/model.npy) · [核验](../../../runs/20261220/EXP-INV-560_202612202129/verified.sha256)

[方案](../../../experiments/research/EXP-INV-560-等暴露邻近交换的协同学习.md) · [统计](../../../runs/20261220/EXP-INV-560_202612202129/metrics.json)
