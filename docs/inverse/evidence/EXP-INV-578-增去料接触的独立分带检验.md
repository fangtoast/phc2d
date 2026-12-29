---
title: EXP-INV-578 增去料接触的独立分带检验
summary: 独立样本四项检验通过，增料接触抬高第三带、去料接触压低第四带
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-578
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 增去料接触的独立分带检验
dataset_scope: 97 个独立起点，776 个候选，固定原样峰谷，192 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-578_202612202219
---

# 增去料接触的独立分带检验

在同一组像素上调整分组方式，使同时修改的同相四邻接触数增加。每个起点比较两种分组的两半平均值。下表为高接触减低接触，单位是归一化频率百万分之一，区间为按起点配对自举的双侧 98.75% 区间。

| 改变分组的一侧 | 第三带 | 第四带 | 固定点宽度 |
|---|---:|---:|---:|
| 增料 | +73.4 [25.1, 122.0] | +3.3 [−6.4, 13.5] | −70.1 [−119.5, −21.9] |
| 去料 | −8.2 [−14.6, −2.0] | −182.0 [−273.7, −99.2] | −173.7 [−262.8, −94.4] |

预设的增料第三带、去料第四带和两侧宽度四项均通过。增料和去料可拉开接触差的起点各有 89 和 95 个，全部 97 个起点参与统计。两侧分别有 61 个起点的宽度下降。逐像素总暴露及对角、轴向二格邻接计数均相同，单点可加模型解释不了两组平均值的差异。

该结论针对高对称点竞争筛选出的新随机场、原样波矢和指定分组。更远位置的共现和高阶相互作用仍可能参与。下一步分别检验独立求解器能否复现和分开设定接触代价能否改善全区设计。

[逐例](../../../runs/20261220/EXP-INV-578_202612202219/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-578_202612202219/verified.sha256)

[方案](../../../experiments/research/EXP-INV-578-增去料接触的独立分带检验.md) · [统计](../../../runs/20261220/EXP-INV-578_202612202219/metrics.json)
