---
title: EXP-INV-434 双向调节竞争带边开隙
summary: 等面积交换在十五例均使两带边向外移动，方向自由法未通过整体优势检验
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-434
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双向调节竞争带边开隙
dataset_scope: 420 标记组 15 个开发起点，40 像素干预，192 网格 FEM 双带加密
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-434_202612201136
---

# 双向调节竞争带边开隙

从同一批无正宽起点出发，在十三点、9×9 网格与两轮极值加密的合并采样上，等面积交换的正宽数最多。下表两个频移均以有利于开隙的方向为正，数值取起点均值。

| 方法 | 第三带峰降低 | 第四带谷升高 | 两侧同时改善 | 正宽 |
|---|---:|---:|---:|---:|
| 只增 | 0.009456 | −0.002609 | 0 | 4 |
| 只减 | −0.003218 | 0.008835 | 0 | 3 |
| 各改 20 个像素 | 0.004125 | 0.003979 | 15 | 7 |
| 方向自由 | 0.002527 | 0.005054 | 10 | 5 |

自由法相对只增、只减、等面积交换的平均宽度差及 98.33% 区间依次为 +0.000733 [−0.000056, 0.001827]、+0.001963 [0.001068, 0.002820]、−0.000524 [−0.001317, 0.000060]。预设整体优势未通过。等面积交换的 7 个正宽中 4 个小于 0.0005，尚不能据此判为可靠开隙。

[435](../../../experiments/research/EXP-INV-435-双向调节开隙全区复核.md) 核验全区开隙，[436](../../../experiments/research/EXP-INV-436-等面积开隙的增减料拆分.md) 检验选址与增减料各自的作用。这里的编号属于 413 新起点，与调频 7 号不同。

[逐例](../../../runs/20261220/EXP-INV-434_202612201136/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-434_202612201136/verified.sha256)

[方案](../../../experiments/research/EXP-INV-434-双向调节竞争带边开隙.md) · [统计](../../../runs/20261220/EXP-INV-434_202612201136/metrics.json)
