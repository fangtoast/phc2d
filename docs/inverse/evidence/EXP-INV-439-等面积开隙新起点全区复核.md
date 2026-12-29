---
title: EXP-INV-439 等面积开隙新起点全区复核
summary: 45 组中交换使 40 组双侧改善，保守新增 28 组。三组原样采样未决，未通过整体判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-439
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等面积开隙新起点全区复核
dataset_scope: B3–B4 TE，48 个新起点和四种修改终点，全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-439_202612201252
---

# 等面积开隙新起点全区复核

48 个起点中，34、39、42 号原样的第三带峰采样变化分别为 0.000684、0.000715、0.000548，超过 0.0005。全部修改终点通过数值检查。五种结构共同有效的起点只有 45 个，未达到预设的 48 个。

| 共同有效的 45 组 | 正宽 | 保守新增 | 第三带峰降低且第四带谷升高 |
|---|---:|---:|---:|
| 原样 | 0 | 0 | — |
| 只增 | 21 | 20 | 0 |
| 只减 | 27 | 26 | 0 |
| 等面积交换 | 28 | 28 | 40 |
| 方向自由 | 28 | 28 | 20 |

交换使第三带峰平均下降 0.003417，第四带谷平均上升 0.006380。相对只增、只减的平均宽度增量分别为 0.003133 和 0.000942，配对 98.75% 区间分别为 [0.001788, 0.004584]、[0.000034, 0.001837]。共同有效组支持两侧同时调节，整体优势仍待确认。

单看全部 48 个交换终点，四个高对称点判为正宽 34 个，全区为 29 个。7、27、32、34、36 号均因漏掉第三带区内峰而误判。34 号仅终点可判定。事后在 45 个有效配对上追加原样第三带较高的一个对角点后，四例误判都被纠正。7 号在原样时对角点就更高，27 号初始差距 0.003164 超出预警区间。预警与追加测点的效果应分开检验。

[逐例结果](../../../runs/20261220/EXP-INV-439_202612201252/design.csv) · [带边位置](../../../runs/20261220/EXP-INV-439_202612201252/new_edges.csv) · [对角回放](../../../runs/20261220/EXP-INV-439_202612201252/risk.csv) · [核验](../../../runs/20261220/EXP-INV-439_202612201252/design.sha256)

[方案](../../../experiments/research/EXP-INV-439-等面积开隙新起点全区复核.md) · [统计](../../../runs/20261220/EXP-INV-439_202612201252/metrics.json)
