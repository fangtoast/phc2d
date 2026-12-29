---
title: EXP-INV-757 固定反向位置的四点配对干预
summary: 固定反向位置后，两类相邻配对平均频宽差均为负。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-757
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 固定反向位置的四点配对干预
dataset_scope: 120 个起点中新增 67 组、移除 69 组，192 网格有限元 14 点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-757_202612210917
---

# 固定反向位置的四点配对干预

固定两个反向位置，只改变四个同向位置的配对。含相邻对的两结构频宽和相对另外两种配对均值，新增介质下降 51.51，移除下降 34.65，双侧 98.75% 区间分别为 [−82.43,−9.95] 和 [−60.97,−5.46]。两个方向各有 59 组下降。全文频率差放大一百万倍。

第四带原最低位置的均差分别为 −62.87 和 −26.05，仅新增方向区间排除零。配对抵消各位置单独贡献，仍有距离和朝向差异。下一步检验原样方向场能否预测配对差。

[逐例](../../../runs/20261221/EXP-INV-757_202612210917/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-757_202612210917/verified.sha256)

[方案](../../../experiments/research/EXP-INV-757-固定反向位置的四点配对干预.md) · [统计](../../../runs/20261221/EXP-INV-757_202612210917/metrics.json)
