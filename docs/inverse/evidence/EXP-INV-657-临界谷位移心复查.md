---
title: EXP-INV-657 临界谷位移心复查
summary: 336855 移心后四组增量仍为正，最大带边变化小于三百万分之一。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-657
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 临界谷位移心复查
dataset_scope: 336855 的两结构局部峰谷，MPB 与 FEM，256 和 320 网格。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-657_202612210453
---

# 临界谷位移心复查

在 655 的外圈极值附近重新布点后，336855 的带宽增量按归一化频率百万分之一计，MPB 两档为 +305、+291，FEM 两档为 +227、+235。原中心复算误差为零，最大带边变化 2.93 以下，四组极值均离开最外圈。该例通过局部移心检查，不能再按全换位必然有害来统计。此次只检查指定窗口，连续全区极值仍需独立搜索。

[逐项比较](../../../runs/20261221/EXP-INV-657_202612210453/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-657_202612210453/verified.sha256)

[方案](../../../experiments/research/EXP-INV-657-临界谷位移心复查.md) · [统计](../../../runs/20261221/EXP-INV-657_202612210453/metrics.json)
