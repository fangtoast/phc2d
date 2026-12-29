---
title: EXP-INV-704 定向生成起点峰谷复核
summary: 384 个起点加密后开隙和目标覆盖判定均不变。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-704
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 定向生成起点峰谷复核
dataset_scope: 703 全 384 个已见定向生成晶胞，正方晶格 B3–B4 TE
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-704_202612210653
---

# 定向生成起点峰谷复核

192 FEM 中，0.44 的 192 例有 140 例开隙、92 例覆盖，0.49 的 192 例有 120 例开隙、52 例覆盖。由四个高对称点扩展到 365 个位置后，两项目标均无覆盖或开隙损失。加密只能缩窄同一频谱的估计带隙，因此没有反向翻转。

这批原样的覆盖判定不能证明额外测点有益。仍需检验边界修改后是否会有竞争峰谷接替，并独立比较历史 MPB。分片总分配 90.61 核时。

[逐例](../../../runs/20261221/EXP-INV-704_202612210653/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-704_202612210653/verified.sha256)

[方案](../../../experiments/research/EXP-INV-704-定向生成起点峰谷复核.md) · [统计](../../../runs/20261221/EXP-INV-704_202612210653/metrics.json)
