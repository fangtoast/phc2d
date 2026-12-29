---
title: EXP-INV-609 全边界组合的逐步双侧重搜
summary: 全边界联合七步得到 FEM 正宽 0.000489，同步 X 路为 −0.000856。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-609
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 全边界组合的逐步双侧重搜
dataset_scope: 269260 从 606 联合终点重新选址，35 个终点逐一重搜
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-609_202612210049
---

# 全边界组合的逐步双侧重搜

同一起点宽度 0.000178。相同七步后，X 路仅按 M 与 X 计算达到 0.003612，全区却为 −0.000856。二十八步时两者进一步分开至 0.005718 和 −0.004131。第三带限制位置发生移动，谷仍在 M。

联合七步全区宽度按顺序约为 305、367、427、454、479、473、489，单位为归一化频率百万分之一。第六步略有退步。冻结终点通过本例 FEM 判据，位置效应受起点和候选范围限制。610 检查 MPB，611 复算共同竞争区域，612 检查分辨率。

[逐步](../../../runs/20261221/EXP-INV-609_202612210049/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-609_202612210049/verified.sha256)

[方案](../../../experiments/research/EXP-INV-609-全边界组合的逐步双侧重搜.md) · [统计](../../../runs/20261221/EXP-INV-609_202612210049/metrics.json)
