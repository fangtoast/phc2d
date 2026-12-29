---
title: EXP-INV-811 相邻与远点带边差迁移
summary: 方向修正改善七组频差误差、四组高低顺序，收益随带序与修改方式变化。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-811
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 相邻与远点带边差迁移
dataset_scope: 360 起点，增减介质、两种匹配、峰谷各两类。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-811_202612211255
---

# 相邻与远点带边差迁移

增加介质且匹配原异相接触数时，第四带谷的近远顺序准确率由 47.22% 升至 96.67%，差的校正区间为 [40.00,58.89] 个百分点。改为匹配净界面变化后由 74.17% 升至 85.00%。另两项通过顺序检验的是等接触的增、减介质第三带峰。

等界面移除介质时第三带顺序由 87.50% 降至 83.61%，第四带频差误差改善未通过。近远位置差异包含各自局部响应，不能全部归于交互项。817 进一步按实算频差衡量选错的代价。

[逐例](../../../runs/20261221/EXP-INV-811_202612211255/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-811_202612211255/verified.sha256)

[方案](../../../experiments/research/EXP-INV-811-相邻与远点带边差迁移.md) · [统计](../../../runs/20261221/EXP-INV-811_202612211255/metrics.json)
