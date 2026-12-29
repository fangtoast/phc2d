---
title: EXP-INV-387 交换与增料的同点比较
summary: 208 个开发状态中 168 个共享 B3 峰位。给两个修改补齐共同测点后，固定点序误选从两次降至一次。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-387
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交换与增料的同点比较
dataset_scope: 386 的 208 个开发状态，交换和增料，580 个候选点加四点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-387_202612200820
---

# 交换与增料的同点比较

在共同网格上，交换与增料有 168 次各自选出的 B3 峰位在对方也达到峰值。以原样峰位比较两者，208 次均为增料的 B3 更低，改用各自峰值也均更低。逐项核对两种频差之差等于两者离开原样峰位的额外频升之差。见 [388](EXP-INV-388-介质包含与交换优势区间.md) 对介质包含关系的检查。

保持原样和减料评分不变，只替换另外两个动作的频谱，四选一误选数如下。共享测点需要额外计算。

| 方案 | 初始 | 两者测点并集 | 共同网格 | 两者全区参考 |
|---|---:|---:|---:|---:|
| 固定点序 | 2 | 1 | 3 | 5 |
| 逐点更新 | 5 | 3 | 3 | 5 |

请求 48 的 32 S 中，增料相对交换的估计裕量差从 −0.000823 变为 +0.001684，参考差为 +0.002158。但只给这两者换上全区参考值时，粗算的原样反而胜出。64 U 中，完整共同网格仍给出 −0.000335，全区参考为 +0.000554。此例的增料受 B4 限制，交换受 B3 限制。仅比较 B3 排序不能判断设计优劣。

[逐对复核](../../../runs/20261220/EXP-INV-387_202612200820/details.csv) · [核验](../../../runs/20261220/EXP-INV-387_202612200820/verified.sha256)

[方案](../../../experiments/research/EXP-INV-387-交换与增料的同点比较.md) · [统计](../../../runs/20261220/EXP-INV-387_202612200820/metrics.json)
