---
title: EXP-INV-707 定向生成改动响应与三任务锁定
summary: 逐点叠加在三任务分别改变 51、22、38 个推荐。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-707
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 定向生成改动响应与三任务锁定
dataset_scope: 384 个生成起点，每组 4096 个子集。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-707_202612210701
---

# 定向生成改动响应与三任务锁定

每组十二次独立修改，原十个坐标共 43668 次求解。相对直接带边叠加，扩大带隙、精准调频和覆盖目标下扩大带隙的推荐均有变化。共 1443 次预测上下带次序倒置。推荐收益由 713 全区验证。

[逐例](../../../runs/20261221/EXP-INV-707_202612210701/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-707_202612210701/verified.sha256)

[方案](../../../experiments/research/EXP-INV-707-定向生成改动响应与三任务锁定.md) · [统计](../../../runs/20261221/EXP-INV-707_202612210701/metrics.json)
