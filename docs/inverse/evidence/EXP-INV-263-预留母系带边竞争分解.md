---
title: EXP-INV-263 预留母系带边竞争分解
summary: 七组扩隙分歧都减少四点竞争损失，六组有符号带宽增加，面积混杂仍需排除。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-263
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 预留母系带边竞争分解
dataset_scope: 242 冻结的 16 个预留母系，243 全区 MPB 结果
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-263_202612192240
---

# 预留母系带边竞争分解

固定和重选在 16 组中有 9 组推荐相同。其余七组都通过数值双门。仅在原带边两点比较，重选平均少得 0.008684。四点内竞争损失平均减少 0.016376，四点外额外损失平均减少 0.000261，全区有符号带宽净增 0.007953。这里用归一化频率差，243 的主指标为相对带隙。

固定方案四点竞争损失超过 0.0005 的有 7 组，重选有 2 组。母系 32 净退步 0.001242，母系 40 净增 0.028116，约占合计增量一半。仅母系 38 增减面积分别相同，需用 264 限制增减量再比较。调频分歧 6 组可判 5 组，覆盖分歧 5 组可判 3 组，带宽不能替代这两项任务评分。

[方案](../../../experiments/research/EXP-INV-263-预留母系带边竞争分解.md) · [统计](../../../runs/20261219/EXP-INV-263_202612192240/metrics.json) · [逐例](../../../runs/20261219/EXP-INV-263_202612192240/pairs.csv) · [核验](../../../runs/20261219/EXP-INV-263_202612192240/verification.log)
