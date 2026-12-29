---
title: EXP-INV-836 更换锚点与增减方向的达标机会
summary: 新锚点未增加可达标起点，加入移除介质后可调准起点由 18 增至 28。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-836
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 更换锚点与增减方向的达标机会
dataset_scope: 360 个起点，原样及三组各三个等面积修改，有限元回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-836_202612211703
---

# 更换锚点与增减方向的达标机会

原样加高场增介质的开隙、调准、覆盖上限分别为 246、18、124，加入新位置增介质保持不变。原样加高场移除介质分别为 242、20、122。全部十项并集与原七项相同，分别为 247、28、131。

在 834 的同分保留规则下，十项总量法达标 246、28、127，方向法 247、28、128。方向法错失 70、140、374 三个覆盖机会。837 对照 807 的余量选择规则，不能把两套规则的差异归因于候选扩充。

[逐例](../../../runs/20261221/EXP-INV-836_202612211703/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-836_202612211703/verified.sha256)

[方案](../../../experiments/research/EXP-INV-836-更换锚点与增减方向的达标机会.md) · [统计](../../../runs/20261221/EXP-INV-836_202612211703/metrics.json)
