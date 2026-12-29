---
title: EXP-INV-679 独立窗口组合推荐
summary: 末轮双窗口相对十二点改变 13 组，相对等额首轮改变 11 组。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-679
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 独立窗口组合推荐
dataset_scope: 正方晶格 B3–B4 TE 1/8.9，120 个独立起点、839 对换位。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-679_202612210542
---

# 独立窗口组合推荐

锁定七臂推荐，120 组内分别去重合计 268 个结构。末轮推荐与全换位、十二点、首轮、跨窗口及单补峰依次有 15、13、11、3、2 组不同。十二点、末轮及首轮均未选择空集。

| 方法 | 原样额外定位查询 | 单对响应查询 |
|---|---:|---:|
| 十二点 | 0 | 10068 |
| 末轮 | 7920 | 11473 |
| 首轮 | 7920 | 11305 |
| 跨窗口 | 7920 | 11466 |
| 单补峰 | 7920 | 10634 |

首轮依 672 也计完整定位成本，首轮和末轮的名义额度相同，实际去重数不同。联合求解复用后共定位 7920 次，单对响应 12772 次，不含此前五峰起点和后续全区验算。带宽效果由 680 和 681 独立检查。

[逐例编码及成本](../../../runs/20261221/EXP-INV-679_202612210542/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-679_202612210542/verified.sha256)

[方案](../../../experiments/research/EXP-INV-679-独立窗口组合推荐.md) · [统计](../../../runs/20261221/EXP-INV-679_202612210542/metrics.json)
