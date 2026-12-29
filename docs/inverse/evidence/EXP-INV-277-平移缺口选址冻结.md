---
title: EXP-INV-277 平移缺口选址冻结
summary: 32 个起点共 1556 个同形缺口位置，重选与随机有 32 处分歧，与固定法有 4 处。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-277
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 平移缺口选址冻结
dataset_scope: 274 同一批起点，四点母体场选址
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-277_202612192333
---

# 平移缺口选址冻结

每个起点均有至少两个可放置的周期 2×2 缺口。逐一核对移除方向、四像素方形和场预测，32 个起点全部保留。96 条选择对应 68 个不同掩膜，其中 3 个与 275 重合，需新增 65 个全区计算。

重选与随机选址在全部 32 组不同，与固定带边法只在 4 组不同。主比较检验利用母体场与带边竞争信息选址相对随机的收益。对重选本身的额外贡献，只有四组能区分两种方法。尚未读取全区性能。

[方案](../../../experiments/research/EXP-INV-277-平移缺口选址冻结.md) · [推荐](../../../runs/20261219/EXP-INV-277_202612192333/choices.csv) · [核验](../../../runs/20261219/EXP-INV-277_202612192333/verification.log)
