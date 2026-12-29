---
title: EXP-INV-722 换位交互五法独立复算
summary: 独立 MPB 复算支持近邻交互、全部交互与联合模型相对线性基准的平均改善，未确认局部几何的独立增益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-722
evidence_level: physical_validation
evidence_date: 2026-12-21
evidence_scope: 换位交互五法独立复算
dataset_scope: 709 和 712 的 120 个已见起点，五法共同有效 117 个，新增 83 个掩膜。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-722_202612210745
---

# 换位交互五法独立复算

五法保守开隙均为 39 个。近邻交互、全部交互与联合模型相对线性基准的平均有符号带宽差分别为 56.98、62.57、24.25，双侧 98.75% 区间分别为 [30.10,91.55]、[34.52,98.29]、[3.19,55.63]。以上数值均放大一百万倍。对应超过两侧误差和的明确胜负分别为 2 比 0、3 比 0、2 比 0。

联合模型相对去除局部几何的版本平均差为 0.27，同尺度区间 [−9.07,9.08]，没有明确胜负。三组共同未决，排除的分歧分别为 1、2、0、0。交互的平均收益没有增加保守开隙数。后续需在新起点单独检验迁移和计算代价。

[五法配对](../../../runs/20261221/EXP-INV-722_202612210745/paired.csv)

[逐例](../../../runs/20261221/EXP-INV-722_202612210745/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-722_202612210745/verified.sha256)

[方案](../../../experiments/research/EXP-INV-722-换位交互五法独立复算.md) · [统计](../../../runs/20261221/EXP-INV-722_202612210745/metrics.json)
