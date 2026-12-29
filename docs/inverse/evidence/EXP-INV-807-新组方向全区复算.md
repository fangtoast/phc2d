---
title: EXP-INV-807 新组方向全区复算
summary: 七项可达的达标数四法均已达到，方向法相对总量提高三项平均得分。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-807
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新组方向全区复算
dataset_scope: 60 个新噪声组，360 个起点与 2160 个有限元修改结果。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-807_202612211244
---

# 新组方向全区复算

原样开隙、调准和覆盖分别为 239、10、115 个。七项中可达 247、28、131 个，四法都达到这些数量，未损失原命中。这批数据上，继续提高排序精度无法增加七项内的达标数。

相对总量，方向法平均相对带宽提高 0.00324 个百分点，247 个共同开隙起点的中心绝对误差减少 0.00002063，未覆盖计零的相对带宽提高 0.00195 个百分点。九项比较通过八项。覆盖得分相对共享系数差的区间为 [−0.00000410, 0.00003123]，未复现 783 的全部优势。810 检验扩大候选。

[逐例](../../../runs/20261221/EXP-INV-807_202612211244/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-807_202612211244/verified.sha256)

[方案](../../../experiments/research/EXP-INV-807-新组方向全区复算.md) · [统计](../../../runs/20261221/EXP-INV-807_202612211244/metrics.json)
