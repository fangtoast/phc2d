---
title: EXP-INV-314 同量选址的邻域模型迁移
summary: 迁移后完整邻域模型的预测和选址均退步，能量校准更稳。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-314
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 同量选址的邻域模型迁移
dataset_scope: 218 的 32 个开发母系，2954 个单向动作，192 组
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-314_202612200213
---

# 同量选址的邻域模型迁移

核验输入摘要、场与动作身份，排除与训练起点相同的掩膜。按方向和 16、32、64 像素分组，组内无重复。每组必须选一次，以四点有符号带宽评价，六组在母系内等权。

| 312 冻结模型 | 带边平均绝对误差 | 距组内最大带宽的平均损失 | 比原样更宽的组数 |
|---|---:|---:|---:|
| 原场公式 | 0.001617 | 0.000473 | 166 |
| 能量校准 | 0.000945 | 0.000458 | 167 |
| 能量和介质占比 | 0.002533 | 0.001852 | 151 |
| 完整邻域 | 0.004255 | 0.005454 | 90 |
| 去介质占比 | 0.002484 | 0.001838 | 153 |
| 平移邻域 | 0.001122 | 0.000468 | 165 |
| 无场 | 0.003945 | 0.006313 | 63 |

完整邻域相对能量校准的误差差值与损失差值的 98.75% 区间分别为 [0.003004, 0.003614] 和 [0.004152, 0.005792]。相对原场公式也均为正。平均带宽变化从能量校准的 +0.003698 降到 −0.001297。已有开发数据包含位置和形状共同变化，尚不能定位失效原因。保留 313 的独立测试，优先检查训练和迁移时的局部邻域分布。

[方案](../../../experiments/research/EXP-INV-314-同量选址的邻域模型迁移.md) · [汇总](../../../runs/20261220/EXP-INV-314_202612200213/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-314_202612200213/choices.csv)
