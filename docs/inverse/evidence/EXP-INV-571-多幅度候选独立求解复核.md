---
title: EXP-INV-571 多幅度候选独立求解复核
summary: 73 个困难起点中有 5 个经 MPB 确认从闭隙变为开隙，两种自由选址在 16 对时均找到 5 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-571
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 多幅度候选独立求解复核
dataset_scope: 569 的 53 个不同局部正宽候选，配对 565 原样
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-571_202612202206
---

# 多幅度候选独立求解复核

MPB 多网格及分辨率复核的 53 个不同候选中，50 个通过数值门。与 565 原样逐个匹配后，困难组有 5 个不同起点从保守闭隙变为保守开隙。原样负宽和终点正宽的绝对值均超过各自采样与分辨率误差和的两倍。下表按策略统计确认新开隙，未入选的候选没有 MPB 标签。

| 选址 | 2 对 | 4 对 | 8 对 | 16 对 |
|---|---:|---:|---:|---:|
| 旧峰自由 | 0 | 1 | 1 | 5 |
| 补峰自由 | 0 | 1 | 1 | 5 |
| 补峰分散 | 0 | 1 | 1 | 4 |

214001042262 原样宽度 −0.002973，分散交换 4、8、16 对后为 +0.000816、+0.002952、+0.005113，16 对自由选址也达到 +0.004772。214001037061 在 8 对时三种方案都仍闭隙，支持共享峰谷复查的纠正。214001023441 两个终点及 214000970046 一个终点未过数值门，保留未决。

确认了困难起点可以通过增加交换幅度打开带隙，尚无某种选址策略独有的成功起点。下一步检验同时抑制竞争峰能否突破自由选址结果。结论限于带宽，未验证目标频率覆盖。

[逐例](../../../runs/20261220/EXP-INV-571_202612202206/design.csv) · [核验](../../../runs/20261220/EXP-INV-571_202612202206/design.sha256)

[方案](../../../experiments/research/EXP-INV-571-多幅度候选独立求解复核.md) · [统计](../../../runs/20261220/EXP-INV-571_202612202206/metrics.json)
