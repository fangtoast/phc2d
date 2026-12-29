---
title: EXP-INV-570 交换幅度的全区开隙验证
summary: 困难组 7 个起点至少有一个全区 FEM 正宽，最大交换量未能保留全部小幅成功
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-570
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交换幅度的全区开隙验证
dataset_scope: 73 个困难起点与 3 个其余起点，53 个不同终点全区 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-570_202612202204
---

# 交换幅度的全区开隙验证

[574 补点更正](EXP-INV-574-交换加深后重闭隙的逐步定位.md)已否定 214001037061 在 8 对时开隙，以下保留原采样结果供比较。

53 个不同终点的 368 点全区 FEM 复核后，困难组有 7/73 个起点在至少一个方案下打开带隙。下表是各固定策略的正宽数，未通过初筛者已在相同测点出现重叠。

| 选址 | 2 对 | 4 对 | 8 对 | 16 对 |
|---|---:|---:|---:|---:|
| 旧峰自由 | 0 | 1 | 3 | 6 |
| 补峰自由 | 0 | 1 | 3 | 6 |
| 补峰分散 | 0 | 1 | 5 | 5 |

补峰自由从 2 对到 16 对新增 6 例，未丢失，双侧精确 p 为 0.03125，未过三项比较的 0.0167 门槛。16 对时两种自由策略的命中一致，分散少 1 例。三项均未证明开隙率提升。

困难组中 214001042262 的补峰分散 16 对给出最宽样本。第三带峰下降 0.003310，第四带谷上升 0.004953，宽度从 −0.003060 到 0.005203。另一个起点 214001037061 在 8 对时两路均开隙，16 对时第三带峰从高对称点转到区内，两路都重闭。下一步逐对回放并等待独立 MPB 复算。

[逐例](../../../runs/20261220/EXP-INV-570_202612202204/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-570_202612202204/verified.sha256)

[方案](../../../experiments/research/EXP-INV-570-交换幅度的全区开隙验证.md) · [统计](../../../runs/20261220/EXP-INV-570_202612202204/metrics.json)
