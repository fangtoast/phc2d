---
title: EXP-INV-460 新起点更新与固定峰位全区对照
summary: 76 对共同有效终点中，更新峰位使平均宽度增加 0.000299，两组分辨率未决。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-460
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 新起点更新与固定峰位全区对照
dataset_scope: 452 的 78 个起点、114 个不同终点，B3–B4 TE 全区 MPB 复核。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-460_202612201439
---

# 新起点更新与固定峰位全区对照

在 76 对共同通过采样和分辨率检查的终点中，更新峰位相对固定峰位平均增宽 0.000299，配对 95% 区间 [0.000104, 0.000512]。29 组增宽、6 组变窄，其余相同。名义正宽从 56 增至 60，超过两倍误差和的正宽从 54 增至 58。41946 和 83370 有终点分辨率误差分别达到 0.000504 和 0.000540，未通过全部 78 对有效的预设条件。

452 新增的四例在全区复核中都由负变正。以下以归一化频率的百万分之一计，括号内为两倍误差和。

| 起点 | 固定峰位 | 更新峰位 | 保守判断 |
|---|---:|---:|---|
| 13149 | −1826 (486) | 1286 (566) | 闭隙转开隙 |
| 73783 | −2006 (200) | 281 (1356) | 闭隙转未决 |
| 80358 | −420 (768) | 2275 (275) | 未决转开隙 |
| 85956 | −508 (541) | 431 (620) | 两者未决 |

另有 94175、104794 从微小正宽进入保守正宽。保守闭隙转开隙仅 13149，反方向为零。29967 仍为反例，宽度从 −0.002711 降到 −0.005244。后续固定点加密仅检查分辨率影响，保留本轮未决记录。

[逐例结果](../../../runs/20261220/EXP-INV-460_202612201439/design.csv) · [分片](../../../runs/20261220/EXP-INV-460_202612201439/shard_ledger.csv) · [核验](../../../runs/20261220/EXP-INV-460_202612201439/design.sha256)

[方案](../../../experiments/research/EXP-INV-460-新起点更新与固定峰位全区对照.md) · [统计](../../../runs/20261220/EXP-INV-460_202612201439/metrics.json)
