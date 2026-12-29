---
title: EXP-INV-915 独立同幅相位检验
summary: 160 对独立同幅晶胞的方向正确率为 54.1%，95% 区间覆盖一半。
page_type: evidence
status: draft
audience: 光子晶体逆向设计研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-28
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-915
evidence_level: solver_replay
evidence_date: 2026-12-28
evidence_scope: 预先冻结 29 波预测后进行 M9 TE MPB 检验与 WSL 抽验
dataset_scope: 160 对独立随机同幅异相晶胞，每对四个低阶目标
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261228/EXP-INV-915_202612280312
---

# 完整功率谱相同时，29 波能否预测目标裕量变化

**独立随机样本未通过方向检验。** 29 波预测正确 346/640 个方向，按 160 对晶胞重抽的 95% 区间为 49.69% 至 58.44%，包含只看功率时平局计半的 50%。四个目标上没有一对发生命中状态翻转。这批证据仅涉及裕量变化。[比较图](../../../runs/20261228/EXP-INV-915_202612280312/comparison.png) · [检验设计](../../../experiments/research/EXP-INV-915-独立同幅相位检验.md)

|样本|晶胞对|方向正确率|29 波平均绝对误差|预测零变化的误差|
|---|---:|---:|---:|---:|
|全体|160|54.06%|0.001773|0.001888|
|双相绕行秩与分量数相同|140|54.64%|0.001671|0.001800|
|上述指标不同|20|50.00%|0.002485|0.002505|

四带对正确率依次为 51.25%、51.25%、53.13%、60.63%。平均绝对误差降低约 6.1%，但跨拓扑子集的方向正确率只有一半。按真实裕量差绝对值至少 0.001 筛选，124 对保留 292 个目标，按对平均的正确率为 59.3%。这是依赖 MPB 结果的事后分层，不能用于事前筛选。[逐对记录](../../../runs/20261228/EXP-INV-915_202612280312/history.csv) · [分层结果](../../../runs/20261228/EXP-INV-915_202612280312/sensitivity.json)

## 与原同幅样本的关系

排除 [899](EXP-INV-899-同幅异相晶胞对.md) 整个候选池的功率谱对称轨道，不按预测筛选。新样本组内亦去重。每对完整傅里叶幅值的最大差为 8.33×10⁻¹⁷。先冻结权重 0.25 的裕量预测，再对 320 个晶胞做 TE、r=64、9×9 居中波矢网格 MPB。M9 单作业 32 核，133 秒，约 1.18 核时。WSL Ubuntu meep_env 复算前两对，带边最大差 2.98×10⁻⁸。[冻结哈希](../../../runs/20261228/EXP-INV-915_202612280312/freeze.sha256) · [抽验与汇总](../../../runs/20261228/EXP-INV-915_202612280312/results.json)

[跨拓扑分裂相似性](EXP-INV-914-多波分裂与同幅对照.md)尚不足以证明 29 波精确捕捉了相位效应。下一步固定这些结构和目标检查倒格基截断的影响。
