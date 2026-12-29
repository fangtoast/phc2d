---
title: EXP-INV-844 调频时的窄隙回退
summary: 预测窄隙时回退恢复九个带隙，六档重选仍调准 83 个，阈值由本批反例选定。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-844
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 调频时的窄隙回退
dataset_scope: 842 全部开发起点的事后有限元回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-844_202612211946
---

# 调频时的窄隙回退

六档重选触发 12 次回退，开隙数从 241 增至 250，调准数仍为 83。对四八联合无原有开隙或达标损失，新增调准 38 个。249 个共同开隙起点的平均中心绝对误差减少 0.001863，99% 区间 [0.001647, 0.002065]。相对未回退版本，共同开隙的平均误差增加 0.000025。

固定路径触发 35 次回退，开隙从 246 增至 251，但丢失 302 的调准，降至 83 个。两种回退对四八联合通过，对未回退各自未通过。重选位置与固定路径回退结果互换 220 和 302 的调准，前者另少保住 214 的带隙。下一步保持阈值固定，复核独立求解器及新母系。

[逐例](../../../runs/20261221/EXP-INV-844_202612211946/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-844_202612211946/verified.sha256)

[方案](../../../experiments/research/EXP-INV-844-调频时的窄隙回退.md) · [统计](../../../runs/20261221/EXP-INV-844_202612211946/metrics.json)
