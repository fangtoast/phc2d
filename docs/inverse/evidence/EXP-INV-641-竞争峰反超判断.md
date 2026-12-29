---
title: EXP-INV-641 竞争峰反超判断
summary: 方向模型漏判较少，反超总错误的差异未排除零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-641
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 竞争峰反超判断
dataset_scope: 633 单位置干预，排除平局后 30163 个比较，其中 8654 个直边。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-641_202612210325
---

# 竞争峰反超判断

32 个起点发生过两处固定峰的高低顺序反转，共 1200 次。局部几何法漏 41 次、误报 26 次，方向法漏 34 次、误报 28 次。前者独对 17 次，后者独对 22 次。几何减方向的错误率差配对 97.5% 区间为 [−0.0413,0.0846] 个百分点。对数能量共错 158 次，交换方向共错 172 次。

直边有 26 个起点发生过 373 次反超，几何法错 5 次，方向法错 4 次，差值区间同样跨零。尽管 637–640 支持方向对频移量的影响，在两峰排序上尚不能确认方向模型稳定优于几何法。两峰是否反超也不等于全区带边是否转移。设计评价仍用 634 和 635。

[事件及误判](../../../runs/20261221/EXP-INV-641_202612210325/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-641_202612210325/verified.sha256)

[方案](../../../experiments/research/EXP-INV-641-竞争峰反超判断.md) · [统计](../../../runs/20261221/EXP-INV-641_202612210325/metrics.json)
