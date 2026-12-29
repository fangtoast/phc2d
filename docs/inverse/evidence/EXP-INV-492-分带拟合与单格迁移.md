---
title: EXP-INV-492 分带拟合与单格迁移
summary: 分带系数进一步改善整步带宽，第三带单格响应略有退步
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-492
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 分带拟合与单格迁移
dataset_scope: 67 个交换起点和 63 组直角单格干预
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-492_202612201630
---

# 分带拟合与单格迁移

共享改为分带拟合后，整步带宽平均绝对误差从 139.19 降至 119.38，第四带单格误差从 24.34 降至 19.79，第三带单格误差由 43.28 升至 44.54。单位为归一化频率的百万分之一，差值双侧 98.33% 区间依次为 [−32.49, −8.08]、[−6.17, −2.92]、[0.02, 2.52]。

整步的预测改善支持进一步检验设计。单格迁移未通过，尤其第三带将双侧填充的系数估得低于只填一侧的系数。需区分同一步内相邻动作的影响。

[逐例](../../../runs/20261220/EXP-INV-492_202612201630/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-492_202612201630/verified.sha256)

[方案](../../../experiments/research/EXP-INV-492-分带拟合与单格迁移.md) · [统计](../../../runs/20261220/EXP-INV-492_202612201630/metrics.json)
