---
title: EXP-INV-192 同形缺口位置对照
summary: 三个案例在相同水平边界模板下均有正负响应，仅 774 的原偏移点与参考点发生胜负变化。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-192
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 同形缺口位置对照
dataset_scope: 57 个同向 2×2 缺口，原两点 FEM 128
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-192_202612191552
---

# 同形缺口位置对照

774 中，缺口位于第 2、3 行起始的边界时，17 处均增强原偏移点优势。位于第 25、26 行起始的边界时，13 处均使 M 点在两点比较中反超。行列从零计，以缺口左上角为准。两个极端位置 (2,44) 与 (25,11) 分别使竞争值变化 +0.001435 和 −0.002695。行号只标识当前晶胞位置，周期平移后应跟随边界和场一起移动。

| 案例 | 增强 | 削弱 | 微小 | 最弱位置 | 最强位置 | 场预测秩相关 |
|---|---:|---:|---:|---|---|---:|
| 774 | 17 | 13 | 0 | (25,11) | (2,44) | 0.9996 |
| 206 | 6 | 12 | 0 | (44,38) | (27,51) | 1.0000 |
| 776 | 6 | 1 | 2 | (38,11) | (38,4) | 1.0000 |

三个结构均有正负变化。776 同一行两处就能反向。206 和 776 均未改变原两点的胜负。竞争值变化绝对值不超过 0.0001 计为微小。缺口位置有重叠，朝向根据场图选择。相同的局部轮廓无法唯一决定响应方向，值得检验缺口与两种场能量集中区的相对位置。

M9 16 核 50 秒。WSL 核验 57 个掩膜、模板、求解位置和竞争值。下一步对极端缺口独立复核全区，不能将 190 的联合交换全区结论套用在单缺口上。

[方案](../../../experiments/research/EXP-INV-192-同形缺口位置对照.md) · [逐例](../../../runs/20261219/EXP-INV-192_202612191552/cases.csv) · [核验](../../../runs/20261219/EXP-INV-192_202612191552/verification.log)
