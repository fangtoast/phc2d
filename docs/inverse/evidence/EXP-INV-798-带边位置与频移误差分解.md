---
title: EXP-INV-798 带边位置与频移误差分解
summary: 39 和 154 的带边都留在原位置，后者的上下带边预测同时偏低。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-798
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 带边位置与频移误差分解
dataset_scope: 783 同批 2016 个修改，按原极值位置是否实算分列。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-798_202612211233
---

# 带边位置与频移误差分解

39 号方案一保持 X、M 两个极值，第三、四带实算减预测为 −0.00052539、−0.00004779。154 号方案六保持 Γ、M，差值为 0.00036935 和 0.00038905。154 主要偏在中心，模型低估了下带边，导致目标落在带隙外。

第三带能匹配原位置的 2006 例中，81 例其他位置优势超过 1e−8，其中 63 例超过 0.0001。10 例未采到原位置。第四带 2016 例中分别为 4 和 4。上下边预测误差同号共 921 例。原位置仍是极值不排除模式变化。799 检验原界面方向对频移预测的作用。

[逐例](../../../runs/20261221/EXP-INV-798_202612211233/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-798_202612211233/verified.sha256)

[方案](../../../experiments/research/EXP-INV-798-带边位置与频移误差分解.md) · [统计](../../../runs/20261221/EXP-INV-798_202612211233/metrics.json)
