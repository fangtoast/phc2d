---
title: EXP-INV-665 离轴竞争峰独立选组
summary: 独立追踪竞争峰谷后 10 组改变选择，两次旧退步均改变换位组合。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-665
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 离轴竞争峰独立选组
dataset_scope: 87 个开发起点，两个分离窗口和 606 对换位响应，尚未检验组合带宽。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-665_202612210514
---

# 离轴竞争峰独立选组

相对 12 点方案，只补第三带峰与只补第四带谷分别改变 6 组选择，同时补点改变 10 组。原样局部搜索共 5741 个测点，606 次单对换位各补两点。与 659 的五臂掩膜相比有 13 个新掩膜。

402834 从前六对改为第 2、3、4、6 对。441348 只补峰会保留原样，只补谷和同时补点分别选择五对和两对。311359 仍保留第 2、6 对。组合评分仅为预测。666 检验能否减少退步并保持正宽。

重建组合时已按第零项为原样校正下标，逐项核对全部单对掩膜、换位数、等面积及旧 12 点结果。

[逐组选择](../../../runs/20261221/EXP-INV-665_202612210514/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-665_202612210514/verified.sha256)

[方案](../../../experiments/research/EXP-INV-665-离轴竞争峰独立选组.md) · [统计](../../../runs/20261221/EXP-INV-665_202612210514/metrics.json)
