---
title: EXP-INV-566 固定点选址收益的带边分解
summary: 两项固定点相对优势的缩减全部来自第三带峰，原样就有遗漏。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-566
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 固定点选址收益的带边分解
dataset_scope: 562 的 76 个起点四组固定点与全区 FEM 逐例比较
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-566_202612202146
---

# 固定点选址收益的带边分解

学习组相对形状的平均宽度差从 +67.8 降到 +23.8，相对 493 交互从 +23.1 降到 +7.8。两次减少的 44.0、15.3 均由第三带峰贡献，第四带谷的贡献为零。单位为归一化频率的百万分之一。

相对形状，固定点获胜的 36 例有 7 例在全区落败；相对 493 的 18 例有 4 例落败。最大单例损失分别为 1430 和 633，对应原样第三带峰就已低估 1864 和 1354。原样第三带峰平均低估 1555。差异不能全部归于修改诱发的峰位变化。

567 将固定候选与训练权重，只加入原样加密峰位。该比较使用额外的原样求解，需单独评价成本。

[分解](../../../runs/20261220/EXP-INV-566_202612202146/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-566_202612202146/verified.sha256)

[方案](../../../experiments/research/EXP-INV-566-固定点选址收益的带边分解.md) · [统计](../../../runs/20261220/EXP-INV-566_202612202146/metrics.json)
