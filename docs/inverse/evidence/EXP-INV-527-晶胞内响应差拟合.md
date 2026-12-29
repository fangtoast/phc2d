---
title: EXP-INV-527 晶胞内响应差拟合
summary: 重新估计方向权重后两批的选址损失都下降，区间跨零，直接拟合也有类似收益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-527
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 晶胞内响应差拟合
dataset_scope: 526 已揭盲的两批 115 个起点，双向交叉拟合，固定第四带谷
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-527_202612201846
---

# 晶胞内响应差拟合

在一批上拟合、另一批上评价，晶胞内响应差拟合得到方向相对权重 0.230 至 0.234。256 网格的平均选址损失如下，单位为归一化频率的百万分之一。

| 评价批 | 场能量 | 绝对升幅拟合 | 晶胞内差值拟合 | 差值拟合相对场能量的胜负 |
|---|---:|---:|---:|---:|
| 494 | 12.92 | 5.36 | 6.37 | 6 胜 1 负 42 平 |
| 511 | 11.73 | 5.69 | 6.27 | 8 胜 4 负 54 平 |

两档网格、两批起点的配对升幅差区间均跨零，未通过。绝对升幅拟合的平均损失更低，尚无证据支持晶胞内差值训练的独立贡献。530 在新起点上只检验固定权重 0.23 相对场能量的增益。

[逐例](../../../runs/20261220/EXP-INV-527_202612201846/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-527_202612201846/verified.sha256)

[方案](../../../experiments/research/EXP-INV-527-晶胞内响应差拟合.md) · [统计](../../../runs/20261220/EXP-INV-527_202612201846/metrics.json)
