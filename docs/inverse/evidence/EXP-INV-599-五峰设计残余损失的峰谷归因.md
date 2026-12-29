---
title: EXP-INV-599 五峰设计残余损失的峰谷归因
summary: 两批形状五峰设计共有三个六点正宽在重搜后消失，均由附近第三带反超主导。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-599
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 五峰设计残余损失的峰谷归因
dataset_scope: 开发 97 与预留 75 个起点，另含相同预留起点的计数和分方向方案
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-599_202612210006
---

# 五峰设计残余损失的峰谷归因

用相同终点的实算频率比较六个目标位置和 427 点重搜。开发组形状五峰正宽从 29 减到 28，预留组从 27 减到 25。第三带峰升高减第四带谷下降的平均差为 101 和 148，按起点配对的 95% 区间为 [−20,200] 和 [69,239]，单位为归一化频率百万分之一。开发组未排除零，两侧仍需保留。

三例翻转的主因都是第三带峰反超，峰距最近的原第三带探针约 0.012 至 0.044。两种学习设计在预留组各从 27 降到 26，翻转也来自同两个起点，分别为计数方案的 269260 和分方向方案的 293503。598 交叉复核。距离近不能证明属于同一局部峰，也不能排除采样更密后出现更高峰。

[逐例](../../../runs/20261221/EXP-INV-599_202612210006/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-599_202612210006/verified.sha256)

[方案](../../../experiments/research/EXP-INV-599-五峰设计残余损失的峰谷归因.md) · [统计](../../../runs/20261221/EXP-INV-599_202612210006/metrics.json)
