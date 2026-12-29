---
title: EXP-INV-843 追加调频的跨求解器检验
summary: MPB 在 231 个实际追加且前后开隙的案例上复现中心频移方向，四点实测校正无稳定额外收益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-843
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 追加调频的跨求解器检验
dataset_scope: 840 中八点方向调频推荐与对应原型，两者共同有效 359 个起点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-843_202612211749
---

# 追加调频的跨求解器检验

标称下加介质 136 例中心均下降，平均下降 0.001058，去介质 95 例均上升，平均上升 0.001015。两组平均带宽变化分别为 −0.000350、+0.000060。两组由目标选址产生，不能把组间差异直接归因于材料增删。216 个起点向目标移动且未越过，新增 14 个达标。越过但更近另增 2 个，偏离方向组损失 1 个。

直接八点、原预测选步、四点校正选步、四点原型分别调准 40、41、41、25 个，内缩后一致。三项平均误差比较均未通过。两种选步已达到两候选的 41 个达标并集，应增加真正不同的修改幅度。该对照的分母和候选集不同于 840 的联合选择。

[逐例](../../../runs/20261221/EXP-INV-843_202612211749/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-843_202612211749/verified.sha256)

[方案](../../../experiments/research/EXP-INV-843-追加调频的跨求解器检验.md) · [统计](../../../runs/20261221/EXP-INV-843_202612211749/metrics.json)
