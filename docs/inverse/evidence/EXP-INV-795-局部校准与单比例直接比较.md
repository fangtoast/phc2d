---
title: EXP-INV-795 局部校准与单比例直接比较
summary: 逐位置与单比例有 112 次选址差异，调频达标净差 1 个，未确认局部校准增益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-795
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 局部校准与单比例直接比较
dataset_scope: 775 已揭晓样本事后直接比较。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-795_202612211150
---

# 局部校准与单比例直接比较

单比例与逐位置分别达标 63、64 个，其中 54 个共同达标。逐位置新增 10 个、丢失 9 个。目标 0.44 净增 4 个，0.49 净减 3 个。达标率差为 0.30 个百分点，按组重抽的描述性 95% 区间为 −2.38 至 2.98 个百分点。

229 个共同开隙者的中心误差平均降幅为 0.00000284，区间为 −0.00004584 至 0.00004857。结果不能判为等效，也未证明逐位置校准优于单比例。后续方法保留统一缩放作为强对照。

[逐例](../../../runs/20261221/EXP-INV-795_202612211150/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-795_202612211150/verified.sha256)

[方案](../../../experiments/research/EXP-INV-795-局部校准与单比例直接比较.md) · [统计](../../../runs/20261221/EXP-INV-795_202612211150/metrics.json)
