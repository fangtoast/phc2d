---
title: EXP-INV-561 独立起点的协同选址验证
summary: 新起点上相邻交换整体不利，学习修正降低联合增益误差，并提高固定点选址收益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-561
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 独立起点的协同选址验证
dataset_scope: 559 全部 76 个起点，每起点四个单次与六个二次交换，修改前确定峰谷
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-561_202612202130
---

# 独立起点的协同选址验证

相邻组合在 76 个新起点仅赢 16 次。与分散组合相比，固定点宽度平均少增加 125.0，其中第三带、第四带分别贡献 −29.3、−95.7。各起点分散位置间隔均至少四格。等面积、等单次暴露的配对支持本批相邻接触整体不利，不能据此断言所有相邻修改都应避免。

| 比较 | 平均差 | 双侧 98.75% 区间 |
|---|---:|---:|
| 相邻相对分散的联合收益 | −125.0 | [−170.2, −78.3] |
| 相对零修正的绝对误差下降 | 51.0 | [41.5, 60.9] |
| 所选宽度相对仅形状 | 67.8 | [38.6, 100.6] |
| 所选宽度相对 493 交互 | 23.1 | [8.9, 40.1] |

数值为归一化频率的百万分之一。学习组相对两个基线分别改变 39、21 次选择。与六种组合中最优方案的平均宽度差，形状、493、学习分别为 85.1、40.3、17.3。方向假设未通过，预测与固定点选址通过。下一步检验全区极值是否改变比较，并与直接避开接触的简单规则对照。

[逐例](../../../runs/20261220/EXP-INV-561_202612202130/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-561_202612202130/verified.sha256)

[方案](../../../experiments/research/EXP-INV-561-独立起点的协同选址验证.md) · [统计](../../../runs/20261220/EXP-INV-561_202612202130/metrics.json)
