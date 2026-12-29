---
title: EXP-INV-471 邻接选址的带边损失分解
summary: 邻接校准唯一损失的 73783 在十三点漏掉第三带峰，第四带谷没有变化。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-471
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻接选址的带边损失分解
dataset_scope: 452 与 465 同批 78 起点，192 网格终点频谱回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-471_202612201538
---

# 邻接选址的带边损失分解

73783 的邻接校准终点在十三点宽度为 +493.7，加密后第三带峰高出 773.0，第四带谷不变，宽度降至 −279.3。直接更新也漏峰 603.1，但仍余 +79.0。单位均为归一化频率的百万分之一。两例新增正宽 30165 和 47419 的邻接校准结果加密后保持 +201.9 和 +356.3。

| 方法 | 十三点正宽 | 287 点正宽 |
|---|---:|---:|
| 直接更新 | 63 | 62 |
| 邻接校准 | 65 | 63 |
| 统一校准 | 63 | 61 |

相对直接更新，邻接校准在十三点平均增宽 62.9，第三带漏峰减少 24.9，第四带漏谷增加 9.2，加密后平均增宽 78.5。相对统一校准，三项分别为增宽 98.1、漏峰减少 10.9、漏谷增加 8.8。平均漏峰减少仍可伴随个别临界结构误判。重点复查点外竞争峰。此处描述性区间不替代 465 的双侧 97.5% 判据。

[逐例分解](../../../runs/20261220/EXP-INV-471_202612201538/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-471_202612201538/verified.sha256)

[方案](../../../experiments/research/EXP-INV-471-邻接选址的带边损失分解.md) · [统计](../../../runs/20261220/EXP-INV-471_202612201538/metrics.json)
