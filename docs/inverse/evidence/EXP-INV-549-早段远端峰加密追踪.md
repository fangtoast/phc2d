---
title: EXP-INV-549 早段远端峰加密追踪
summary: 加密后两分支均通过截面峰位平滑判据。峰位移动先于原远端参考点的投影反转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-549
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 早段远端峰加密追踪
dataset_scope: 59410 两分支，插值首段按 1/64 加密，192 和 256 两网格
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-549_202612202034
---

# 早段远端峰加密追踪

形状分支在 548 首步中移动 0.375 的现象，细分后由三个 0.125 的位移构成。两网格结果一致，合并全部路径后均通过峰站连续性判据。未观察到符合预设距离和下陷条件的分离峰对。

| 分支 | 首次离开起始峰站 | 首次到达 0.5 站 | 543 原参考点首次投影反转 |
|---|---:|---:|---:|
| 形状 | 1/64 | 7/64 | 10/64 |
| 交互 | 2/64 | 6/64 | 46/64 |

此处对应 543 的全形状与全交互两条原配对路径。两种情况下，等到旧点的模态投影反转才重新搜索都会错过前期峰位移动。该顺序无法确定因果关系，截面采样也不能排除其他位置的竞争峰。后续设计可检测旧点附近的频率斜率，提前追踪带边并在全区检验带宽。

[逐例](../../../runs/20261220/EXP-INV-549_202612202034/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-549_202612202034/verified.sha256)

[方案](../../../experiments/research/EXP-INV-549-早段远端峰加密追踪.md) · [统计](../../../runs/20261220/EXP-INV-549_202612202034/metrics.json)
