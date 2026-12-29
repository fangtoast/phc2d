---
title: EXP-INV-784 覆盖误差分解与风险选址
summary: 十点覆盖的三次可达失误中，按方案匹配历史残差改正两次，尚待新噪声检验。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-784
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 覆盖误差分解与风险选址
dataset_scope: 384 个已见 B3–B4 TE 起点，原样五峰五谷，组内相关。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-784_202612211105
---

# 覆盖误差分解与风险选址

共享系数、方向预测、方向加残差重采样分别覆盖 164、163、165 个，未覆盖计零的平均相对带宽分别为 2.5611%、2.5548%、2.5752%。风险法改选 23 次。用同目标其他组的上下带边联合误差重算各方案预期得分，112 改选 5，505 保留原样，507 仍失败。

505 的方向选择把原样换成增加介质的相邻方案。以上带边减目标计，预测余量为 220.07，代入实算三点和单点后为 −130.70，组合实算为 −19.29，单位均为归一化频率的百万分之一。原样场替代实算分项的差值为 350.76，其余误差为 −111.41，二者部分抵消。仅修正相邻交互仍可能高估余量。数据已揭晓，785 和 786 检验此观察能否迁移到新噪声。

[逐例](../../../runs/20261221/EXP-INV-784_202612211105/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-784_202612211105/verified.sha256)

[方案](../../../experiments/research/EXP-INV-784-覆盖误差分解与风险选址.md) · [统计](../../../runs/20261221/EXP-INV-784_202612211105/metrics.json)
