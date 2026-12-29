---
title: EXP-INV-873 逐点选址盲验新组生成
summary: 三套冻结权重生成 64 组共 384 个新噪声起点。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-873
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 逐点选址盲验新组生成
dataset_scope: 两个目标频率，同一生成器的新噪声。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-873_202612220754
---

# 逐点选址盲验新组生成

N56 生成 384 个不同掩膜，WSL 核验通过。此处仅检查生成身份及精确重复，近似等价关系由 874 检查。全组保留至几何隔离，不按带隙筛选。

[逐例](../../../runs/20261222/EXP-INV-873_202612220754/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-873_202612220754/verified.sha256)

[方案](../../../experiments/research/EXP-INV-873-逐点选址盲验新组生成.md) · [统计](../../../runs/20261222/EXP-INV-873_202612220754/metrics.json)
