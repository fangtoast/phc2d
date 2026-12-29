---
title: EXP-INV-265 局部场与等面积带边预测
summary: 局部场能识别更多四点内转移，但高估了竞争损失幅度。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-265
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 局部场与等面积带边预测
dataset_scope: 243 的 229 个不同编辑，16 个母系
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-265_202612192301
---

# 局部场与等面积带边预测

222 个可判编辑中 76 个出现四点内竞争损失超出 0.0005，另 7 个编辑未决。局部场预测检出 62 个、误报 16 个，分相平均的面积对照检出 37 个、误报 14 个。下带边分别检出 58/70 和 32/70，上带边分别为 8/12 和 9/12。46 个可判编辑在四点之外仍有超限漏差。

| 预测 | 下侧结构均值 / 母系等权 | 上侧结构均值 / 母系等权 | 两侧最大值结构均值 / 母系等权 |
|---|---:|---:|---:|
| 局部场 | 0.004044 / 0.004021 | 0.000558 / 0.000551 | 0.004378 / 0.004351 |
| 面积 | 0.002115 / 0.002165 | 0.000480 / 0.000474 | 0.002184 / 0.002232 |
| 原锚不动 | 0.002077 / 0.002148 | 0.000498 / 0.000492 | 0.002294 / 0.002363 |

表中为竞争损失的绝对预测误差。局部场预测两侧最大损失平均 0.006327，实算 0.002294。12 个母系有 116 对增减量相同且总竞争损失差超限的编辑，局部场判对 94 对、判反 7 对、平局 15 对。平局半分，母系等权得分 87.74%，面积对照全平。配对共享结构，既有位置也有形状差异。下一步校准幅度并单独评价选址。

[方案](../../../experiments/research/EXP-INV-265-局部场与等面积带边预测.md) · [统计](../../../runs/20261219/EXP-INV-265_202612192301/metrics.json) · [等面积配对](../../../runs/20261219/EXP-INV-265_202612192301/pairs.csv) · [核验](../../../runs/20261219/EXP-INV-265_202612192301/verification.log)
