---
title: EXP-INV-810 多位置方向设计复核
summary: 四十九选一方向法三项得分对三个对照均通过，较同规模总量法各多一个达标。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-810
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 多位置方向设计复核
dataset_scope: 60 组 360 个起点，有限元核验七项和扩容推荐。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-810_202612211251
---

# 多位置方向设计复核

开隙、调频和覆盖达标数依次为七选一方向法 247、28、131，四十九选一总量法 248、29、133，共享系数 249、29、133，方向法 249、30、134。四法均保住原达标。方向法相对同规模总量法平均相对带宽增加 0.01149 个百分点，248 个共同开隙起点中心绝对误差降低 0.00007251，未覆盖计零的相对带宽增加 0.02398 个百分点。

九项比较通过的是平均得分与达标数不下降的联合判据，不能由此断言达标率显著提高。只求解推荐与原七项，未取得全部四十九项最优值。816 对比原七项实算上限，820 检查个例影响，815 用 MPB 复核。

[逐例](../../../runs/20261221/EXP-INV-810_202612211251/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-810_202612211251/verified.sha256)

[方案](../../../experiments/research/EXP-INV-810-多位置方向设计复核.md) · [统计](../../../runs/20261221/EXP-INV-810_202612211251/metrics.json)
