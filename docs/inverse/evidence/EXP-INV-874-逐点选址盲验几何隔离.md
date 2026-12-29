---
title: EXP-INV-874 逐点选址盲验几何隔离
summary: 几何隔离后保留 58 个完整组、348 个起点。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-874
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 逐点选址盲验几何隔离
dataset_scope: 384 个候选，与 70202 个参考掩膜及批内前序比较。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-874_202612220754
---

# 逐点选址盲验几何隔离

周期平移、旋转及镜像下，按相差至多 81 个像素判近似等价。378 个起点单独通过，剔除不完整组后保留 348 个，超过预设的 48 组门槛。隔离只针对所列参考集合，后续按整组评估同生成器的新噪声。

[逐例](../../../runs/20261222/EXP-INV-874_202612220754/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-874_202612220754/verified.sha256)

[方案](../../../experiments/research/EXP-INV-874-逐点选址盲验几何隔离.md) · [统计](../../../runs/20261222/EXP-INV-874_202612220754/metrics.json)
