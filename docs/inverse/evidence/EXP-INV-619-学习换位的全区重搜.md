---
title: EXP-INV-619 学习换位的全区重搜
summary: 三种模型在同样的 29 个起点上得到正宽，方向法未确认优于几何法。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-619
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 学习换位的全区重搜
dataset_scope: 74 个已见起点的五折预测终点，192 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-619_202612210140
---

# 学习换位的全区重搜

增减比例、局部几何、方向能量的平均有符号宽度分别为 −1988、−1918、−1890，单位为归一化频率百万分之一。方向法相对前两者的均值差依次为 97 和 28，配对 97.5% 区间分别为 [50,145] 和 [−11,68]。三个模型的正宽数和起点名单完全相同，整组设计收益判据未通过。三者在推断时均不使用测试起点的逐位置翻转结果，仍需起点锚点及场，不能据此直接推算端到端加速。

在 618 的单点实算叠加复评中，将三个模型截到各起点共同的最短步数，方向模型相对几何模型 30 胜 38 负 6 平，平均差约 5.5，描述性 95% 区间 [−7.5,18.4]。这项事后诊断只比较预测路径，终点实算依照各自的停止条件。三者互补峰谷未造成正宽翻转，但 205264 的比例与几何方案均损失 571。620 将与 615 共同检查漏峰。M9 分配 187.41 核时。

[逐组重搜](../../../runs/20261221/EXP-INV-619_202612210140/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-619_202612210140/verified.sha256) · [同步数诊断](../../../runs/20261221/EXP-INV-618_202612210138/prefix.json)

[方案](../../../experiments/research/EXP-INV-619-学习换位的全区重搜.md) · [统计](../../../runs/20261221/EXP-INV-619_202612210140/metrics.json)
