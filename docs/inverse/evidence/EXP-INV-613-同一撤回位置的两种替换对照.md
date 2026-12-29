---
title: EXP-INV-613 同一撤回位置的两种替换对照
summary: 同一处撤回后，单峰选址使内部峰反升，联合选址同时压低内部峰并抬高谷。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-613
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 同一撤回位置的两种替换对照
dataset_scope: 269260 的 606 联合终点，两条七步路径，192 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-613_202612210102
---

# 同一撤回位置的两种替换对照

以 64×64 掩膜零基行列表示。两者第一步均撤回 (20,61) 的增料。转至 (4,20) 时，X 频率下降 534，M 谷升高 223，但第三带全区最高频率升高 238，宽度减少 15。转至 (14,41) 时，X 升高 62，内部峰降低 24，M 谷升高 103，宽度增加 127。单位为归一化频率百万分之一。

走完七步，联合方案的内部峰降低 127，M 谷升高 184，合计增宽 312。单峰方案 X 降低 2771，原内部峰位置反升 980，最高点再移动造成额外损失 563，M 谷升高 509，净宽度减少 1034。计算以未取整数据为准。

本例中，联合方案的三点实算相对叠加预测偏差约 −26，重搜没有再损失宽度；单峰方案两项分别约 +1158 和 −563。这里区分了响应叠加误差和带边位移损失。所选位置受单一起点的场分布影响，需在其他起点比较。

[逐步分解](../../../runs/20261221/EXP-INV-613_202612210102/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-613_202612210102/verified.sha256)

[方案](../../../experiments/research/EXP-INV-613-同一撤回位置的两种替换对照.md) · [统计](../../../runs/20261221/EXP-INV-613_202612210102/metrics.json)
