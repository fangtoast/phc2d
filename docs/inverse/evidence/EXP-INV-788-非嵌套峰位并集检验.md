---
title: EXP-INV-788 非嵌套峰位并集检验
summary: 合并原峰谷与全区结果后，三任务最优选择及九项比较结论均保持。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-788
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 非嵌套峰位并集检验
dataset_scope: 沿用 781 的 384 个已见起点、64 组。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-788_202612211118
---

# 非嵌套峰位并集检验

改后带边有差异的 13 例集中于本批编号 206、465、476。十点与 365 点之间、365 点与并集之间，384 个起点在三任务的实算最优选择均未改变。方向项在扩隙与调频上仍通过六项比较，覆盖三项仍未通过。此处只检查七个候选中最优者，不表示全部候选的次序相同或极值已连续收敛。后续保留新噪声全区验证。

[逐例](../../../runs/20261221/EXP-INV-788_202612211118/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-788_202612211118/verified.sha256)

[方案](../../../experiments/research/EXP-INV-788-非嵌套峰位并集检验.md) · [统计](../../../runs/20261221/EXP-INV-788_202612211118/metrics.json)
