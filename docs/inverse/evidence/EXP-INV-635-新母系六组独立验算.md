---
title: EXP-INV-635 新母系六组独立验算
summary: 方向预选优于对数能量，未证实优于局部几何。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-635
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新母系六组独立验算
dataset_scope: 87 个新起点六臂，337 个去重掩膜，二值 MPB 复核。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-635_202612210252
---

# 新母系六组独立验算

三种限额方法共同有效 84/87 组，均有相同的 32 个保守正宽。方向预选相对对数能量的平均带宽差为 +22.26，配对 97.5% 区间 [4.16,41.37]。相对局部几何为 +11.29 [−5.84,29.20]。单位为归一化频率百万分之一。第二项未排除零，预设主比较未通过。

| 方向预选的对照 | 双方有效 | 平均带宽差 | 保守正宽（方向预选 / 对照） |
|---|---:|---:|---:|
| 方向直接设计 | 85 | +87.78 | 31 / 31 |
| 全边界 | 86 | −11.36 | 32 / 32 |
| 五峰起点 | 85 | +728.02 | 31 / 26 |

各臂未决依次为 3、2、1、2、1、1。M9 分配 209.93 核时，WSL Ubuntu meep_env 核验 3161 个阶段共 720090 个波矢。636 的时间节省限于选址和 FEM 验算，不能推断等质量。另用 645 和 651 检查预选后的拒绝决策。

[逐例](../../../runs/20261221/EXP-INV-635_202612210252/design.csv) · [核验](../../../runs/20261221/EXP-INV-635_202612210252/design.sha256)

[方案](../../../experiments/research/EXP-INV-635-新母系六组独立验算.md) · [统计](../../../runs/20261221/EXP-INV-635_202612210252/metrics.json)
