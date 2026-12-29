---
title: EXP-INV-422 单向修改模态联合预测组合响应
summary: 单向模态联合投影降低组合频率误差，选择损失差区间仍触零
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-422
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 单向修改模态联合预测组合响应
dataset_scope: 421 的 132 对等面积修改，128 网格投影与 192 网格十三点决策复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-422_202612201053
---

# 单向修改模态联合预测组合响应

用原样、仅增和仅减结构的各六个模态表示组合后的场，再在这个子空间求第三、四条能带。单向频率与 [421](EXP-INV-421-等面积增减料的距离与组合预测.md) 完全一致，投影频率满足同网格变分上界检查。与先将频移相加再重选带边相比，128 网格组合频率平均绝对误差从 88.03 降至 10.51，降低 77.52，按起点配对的 97.5% 区间 [65.69,89.75]。单位为归一化频率的百万分之一。

近配误差从 159.67 降至 21.02，远配从 16.40 降至约 0.000031。WSL 另取两处远配和一处近配，从掩膜重新求四种结构，复现同网格差异。远配的极小误差仅衡量同一离散空间上投影与完整特征求解的差别，不能视为连续物理频率精度。

在 192 网格十三点比较中，选对从 129/132 增到 132/132，平均宽度损失从 4.66 降至零，但减少量区间 [0,11.27] 仍含零。两法正宽均为 4 次。组合最优仅 6 次，下一步应让多个组合直接竞争，检验能否帮助选址。尚未验证全区或实际计算加速。

[逐项比较](../../../runs/20261220/EXP-INV-422_202612201053/choices.csv) · [核验](../../../runs/20261220/EXP-INV-422_202612201053/verified.sha256) · [抽查](../../../runs/20261220/EXP-INV-422_202612201053/recheck.sha256)

[方案](../../../experiments/research/EXP-INV-422-单向修改模态联合预测组合响应.md) · [统计](../../../runs/20261220/EXP-INV-422_202612201053/metrics.json)
