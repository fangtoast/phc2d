---
title: EXP-INV-577 跨幅度共享峰谷的开隙复核
summary: 共享峰谷后困难组可达起点由七个降为六个，最宽样本保留
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-577
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 跨幅度共享峰谷的开隙复核
dataset_scope: 53 个终点，原 368 点联合七点、60 个共享坐标和四轮加密
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-577_202612202218
---

# 跨幅度共享峰谷的开隙复核

原 368 点与补充测点联合取最不利带边，53 个不同终点中有两个从正宽变为非正，均来自 214001037061。困难组可达数由 7 降至 6/73，均能由补峰自由 16 对获得。同幅度下旧峰自由命中同样六例。214001042262 的分散 16 对仍为最宽，宽度 0.005203。

| 选址 | 2 对 | 4 对 | 8 对 | 16 对 |
|---|---:|---:|---:|---:|
| 旧峰自由 | 0 | 1 | 2 | 6 |
| 补峰自由 | 0 | 1 | 2 | 6 |
| 补峰分散 | 0 | 1 | 4 | 5 |

补峰自由 16 对相对 2 对的双侧精确 p 为 0.03125，高于 0.0167，两项同幅度对照的 p 均为 1。三项均未通过。分散路径仍有一例从 8 对正宽转为 16 对非正，待 MPB 确认。共享来自已算终点，仅用于评价。上述结果更新 [570](EXP-INV-570-交换幅度的全区开隙验证.md) 的可达数。

[逐例](../../../runs/20261220/EXP-INV-577_202612202218/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-577_202612202218/verified.sha256)

[方案](../../../experiments/research/EXP-INV-577-跨幅度共享峰谷的开隙复核.md) · [统计](../../../runs/20261220/EXP-INV-577_202612202218/metrics.json)
