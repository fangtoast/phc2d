---
title: EXP-INV-191 边界几何排序迁移
summary: 邻域介质占比差未通过跨案例排序，两点场响应排序在三个案例上均较强。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-191
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 边界几何排序迁移
dataset_scope: 每例 96 个随机合法交换，原参考点与偏移点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-191_202612191549
---

# 边界几何排序迁移

774 上选出的几何量为 17×17 邻域的介质占比差，按添入处减移出处计算。固定正方向后，206 的秩相关为负，未达到两例同向的预期。下表对比两点竞争值变化的 Spearman 相关及按几何排序后首尾各 12 例的平均差。

| 案例 | 几何相关 | 高组减低组 | 两点场预测相关 | 对角差相近时场排序正确 | 场预测相近时对角差排序正确 |
|---|---:|---:|---:|---:|---:|
| 774 | 0.326 | 0.001355 | 0.999 | 124/124 | 61/122 |
| 206 | −0.065 | 0.000149 | 0.968 | 119/120 | 97/159 |
| 776 | 0.470 | 0.000690 | 0.994 | 110/110 | 63/99 |

两类匹配各覆盖 774 的 77、77 个候选，206 的 84、79 个，776 的 61、69 个。配对可共享候选。母体场响应为偏移点与参考点的同带场能量按频率加权后的差，再按介质增减位置求和并区分 B3、B4 方向。需要母体物理信息。后续检验固定形状后位置效应是否保留。

M9 32 核 50 秒，WSL 核验 288 个子体的身份、面积、拓扑、周长、频率与秩相关。只有三个已知母体，不能据此推断未见母系设计收益。

[方案](../../../experiments/research/EXP-INV-191-边界几何排序迁移.md) · [冻结规则](../../../runs/20261219/EXP-INV-191_202612191549/rule.json) · [统计](../../../runs/20261219/EXP-INV-191_202612191549/metrics.json) · [核验](../../../runs/20261219/EXP-INV-191_202612191549/verification.log)
