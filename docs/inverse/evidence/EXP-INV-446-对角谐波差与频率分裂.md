---
title: EXP-INV-446 对角谐波差与频率分裂
summary: 单一对角谐波差未能稳定预测交换后的两方向频差变化
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-446
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角谐波差与频率分裂
dataset_scope: 48 个开发起点与 15 个迁移起点，192 网格 FEM 两点回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-446_202612201315
---

# 对角谐波差与频率分裂

用 48 个交换样本拟合得到斜率 −0.08097。冻结斜率后，15 个区内峰起点上的变化方向只判对 9 例，同起点匹配随机交换判对 7 例。两项都未达到 11 例要求。

| 修改 | 频差不变的平均绝对误差 | 谐波估计误差 | 误差下降 97.5% 区间 |
|---|---:|---:|---|
| 指定交换 | 0.001489 | 0.001397 | [−0.000170, 0.000363] |
| 匹配随机交换 | 0.001002 | 0.001007 | [−0.000102, 0.000090] |

直接沿用原来较高的对角方向，在开发组判对 45/48，在两组迁移交换中均为 15/15，谐波校正未增加正确数。开发组 27、32、34、36 号的两个对角点也都保留相对次序。下一步优先研究较高对角点与原四点最高点之间的竞争。这里只检验了两个固定波矢，不能据此判定全区带边。

[逐例](../../../runs/20261220/EXP-INV-446_202612201315/signed.csv) · [核验](../../../runs/20261220/EXP-INV-446_202612201315/verified.sha256)

[方案](../../../experiments/research/EXP-INV-446-对角谐波差与频率分裂.md) · [统计](../../../runs/20261220/EXP-INV-446_202612201315/metrics.json)
