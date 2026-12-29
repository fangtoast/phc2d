---
title: EXP-INV-834 新锚点两侧带边与设计转化
summary: 两侧方向信息改善三个平均得分，四种方法各自的达标数完全相同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-834
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新锚点两侧带边与设计转化
dataset_scope: 360 个起点，原样与三个新位置增介质方案，有限元事后对照。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-834_202612211701
---

# 新锚点两侧带边与设计转化

1080 个修改的第四带谷均在 M，谷值与原谷单点实算最大差为零。第三带峰有 19 个位置到原峰及其反向的周期最短距离至少为 0.125。

相对总量法，双侧方向法的平均相对带宽增加 0.00241 个百分点，244 个共同开隙样本的中心误差降低 0.00001728，未覆盖计零的相对带宽增加 0.00146 个百分点。只替换第四带也通过三个比较，在其上加入第三带仅带宽通过。

四法各有 244 个开隙、17 个调准、123 个覆盖。835 直接检查候选之间是否存在不同的达标结果。

[逐例](../../../runs/20261221/EXP-INV-834_202612211701/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-834_202612211701/verified.sha256)

[方案](../../../experiments/research/EXP-INV-834-新锚点两侧带边与设计转化.md) · [统计](../../../runs/20261221/EXP-INV-834_202612211701/metrics.json)
