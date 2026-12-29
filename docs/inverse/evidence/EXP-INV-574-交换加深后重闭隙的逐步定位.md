---
title: EXP-INV-574 交换加深后重闭隙的逐步定位
summary: 补入区内峰后两路第 8 至 16 对全部重叠，原先的重闭隙判断撤回
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-574
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交换加深后重闭隙的逐步定位
dataset_scope: 214001037061 两路各九个幅度，192 FEM 共享两处区内峰
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-574_202612202211
---

# 交换加深后重闭隙的逐步定位

[570 的逐点筛查](EXP-INV-570-交换幅度的全区开隙验证.md)在第 8 对时给出自由与分散两路宽度 +0.000395 和 +0.000526。补入第 16 对发现的区内峰并重新加密后，分别变为 −0.001123 和 −0.001141。两路从第 8 对到第 16 对均有更高的区内峰，全程没有正宽。撤回本例先开隙再闭合的解释，570 困难组的 7 个可达起点数需要下调。

自由路径最大单步下降出现在第 11 对，第三带峰升高 0.000597，第四带谷升高 0.000114。分散路径第 12 对下降最大，第三带峰升高 0.000706，第四带谷下降 0.000097。这些增量发生在已重叠的能带上。

旧七点复算一致。此前的局部加密从高对称点出发，遗漏了远处更高的峰。下一步把其他终点发现的位置加入全部候选的共同复核。

[逐对结果](../../../runs/20261220/EXP-INV-574_202612202211/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-574_202612202211/verified.sha256)

[方案](../../../experiments/research/EXP-INV-574-交换加深后重闭隙的逐步定位.md) · [统计](../../../runs/20261220/EXP-INV-574_202612202211/metrics.json)
