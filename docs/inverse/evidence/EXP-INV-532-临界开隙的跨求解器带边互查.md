---
title: EXP-INV-532 临界开隙的跨求解器带边互查
summary: 交互和形状两组共五次稀疏正宽转负，补入全区第三带峰位置即可在两档 FEM 复现。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-532
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 临界开隙的跨求解器带边互查
dataset_scope: 99 个起点，交互和第三带形状两组共 198 个终点，FEM 与 MPB 带边交叉查询
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-532_202612201910
---

# 临界开隙的跨求解器带边互查

192 网格原带边逐项复现。交互组 99 个、形状组 96 个终点各自通过 MPB 数值检查。下表列出从 FEM 正宽转为 MPB 非正宽的所有有效终点，单位为归一化频率的百万分之一。补入 MPB 的峰谷位置后，五例的第四带谷值均未再降低，缩窄全部来自第三带峰升高。

| 起点 | 方法 | 192 补点前后 | 256 原峰谷与补点后 | MPB 全区宽度 | MPB 误差界 |
|---|---|---:|---:|---:|---:|
| 59410 | 交互 | +449 → −747 | +473 → −723 | −532 | 417 |
| 78995 | 交互 | +35 → −470 | +41 → −461 | −388 | 782 |
| 86673 | 交互 | +293 → −313 | +313 → −292 | −189 | 834 |
| 59410 | 形状 | +2 → −861 | +12 → −837 | −684 | 403 |
| 86673 | 形状 | +297 → −361 | +317 → −341 | −247 | 831 |

只有 59410 两种方法的 MPB 负宽超过误差界。78995 和 86673 仍不能确认闭隙。20788 的交互在 192 补点前后均负，形状均正。256 只计算四个位置。535 将从原 FEM 峰出发检验能否自主发现漏掉的峰。

[逐例](../../../runs/20261220/EXP-INV-532_202612201910/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-532_202612201910/verified.sha256)

[方案](../../../experiments/research/EXP-INV-532-临界开隙的跨求解器带边互查.md) · [统计](../../../runs/20261220/EXP-INV-532_202612201910/metrics.json)
