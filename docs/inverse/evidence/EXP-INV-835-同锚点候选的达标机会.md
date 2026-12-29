---
title: EXP-INV-835 同锚点候选的达标机会
summary: 同一新锚点的三种修改在 360 个起点上没有一次改变三任务达标状态。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-835
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 同锚点候选的达标机会
dataset_scope: 804 原样和 819 新位置，逐起点检查三个候选与原样。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-835_202612211703
---

# 同锚点候选的达标机会

加入保留原样后，开隙、调准、覆盖分别有 8、14、16 个起点可以通过选择改变成败，其中原样失败而修改可达标的分别为 5、7、8 个。原样达标数为 239、10、115，四项并集为 244、17、123。834 四法均未漏掉可达标起点。

19 个第三带远移方案来自 7 个起点。即使在这些起点，三个修改的达标状态也一致。这里的连续频差仍有区别。836 将同一位置比较扩展到更多锚点和增减方向。

[逐例](../../../runs/20261221/EXP-INV-835_202612211703/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-835_202612211703/verified.sha256)

[方案](../../../experiments/research/EXP-INV-835-同锚点候选的达标机会.md) · [统计](../../../runs/20261221/EXP-INV-835_202612211703/metrics.json)
