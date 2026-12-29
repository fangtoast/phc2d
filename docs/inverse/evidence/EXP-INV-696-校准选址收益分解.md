---
title: EXP-INV-696 校准选址收益分解
summary: 校准新增的两组开隙主要来自原峰谷改善，丢失的一组受第三带其他峰限制。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-696
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 校准选址收益分解
dataset_scope: 675 与 692 五峰最小同批 120 对终点，192 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-696_202612210641
---

# 校准选址收益分解

平均带宽差为 +31.51，其中原峰谷处 −3.10，第三带峰接替损失减少 28.42，第四带谷接替损失减少 6.19。单位均为归一化频率百万分之一。692 的平均差区间跨零。

新增两组的原峰谷带宽平均增加 474.28，第三带接替消耗其中 13.29。丢失一组的原峰谷处仍增加 59.76，但第三带额外损失 397.11，净减 337.35。平均来源与越过零点的来源不同。

只取共同 355 点时两法各开 38 组，细化到各自 427 点后未校准减少一组。净新增一组依赖细化，需重点复核三个开闭不同的起点。

[逐组分解](../../../runs/20261221/EXP-INV-696_202612210641/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-696_202612210641/verified.sha256)

[方案](../../../experiments/research/EXP-INV-696-校准选址收益分解.md) · [统计](../../../runs/20261221/EXP-INV-696_202612210641/metrics.json)
