---
title: EXP-INV-725 固定带边增益与竞争损失
summary: 两组固定位置改善但重选退步，598133 的损失来自第四带谷。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-725
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 固定带边增益与竞争损失
dataset_scope: 120 组有限元响应，14 点预测对照加密结果。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-725_202612210751
---

# 固定带边增益与竞争损失

598133 全换位后固定位置带宽 0.007883，重选损失 0.005681 全来自第四带。末轮组合把损失降到 0.000071。576863 的第三带损失 0.000306，末轮仍退步。原样共享坐标补点相对原 1588 点的最大偏差为 0.000424。

全换位损失超过 0.0005 的 9 组中，单对叠加与二阶校正均检出 5 组，均无误报。排除 598133 后两法相对零预测的绝对误差均值改善分别为 50.13 和 65.51 个归一化频率百万分之一，98.75% 区间下界为 17.69 和 32.30。需定位漏报来自坐标遗漏还是叠加失真。

[逐例](../../../runs/20261221/EXP-INV-725_202612210751/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-725_202612210751/verified.sha256)

[方案](../../../experiments/research/EXP-INV-725-固定带边增益与竞争损失.md) · [统计](../../../runs/20261221/EXP-INV-725_202612210751/metrics.json)
