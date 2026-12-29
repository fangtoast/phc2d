---
title: EXP-INV-741 等界面选址的调频损失
summary: 等界面选择的排序改善尚未转化为稳定的调频误差下降。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-741
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 等界面选址的调频损失
dataset_scope: 1175 对已见修改，347 个起点，原十点有限元。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-741_202612210830
---

# 等界面选址的调频损失

强制二选一时，共享共边斜率相对界面变化模型改变 52 次选择。在双方均开隙的 784 对中，31 胜 15 负，按晶胞等权的中心绝对误差减少 1.35，区间 [−5.50,7.91]。允许保留原样时改变 28 次选择，共同开隙中 17 胜 8 负，平均改善 1.41，区间 [−4.44,6.97]。单位为归一化频率的百万分之一。

两模型在强制选择中均达标 46 次，允许保留原样时均达标 58 次，六项主要比较均未通过。739 的排序正确率只计方向，不计一次选错造成的误差大小。742 复核可达标机会。

[逐例](../../../runs/20261221/EXP-INV-741_202612210830/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-741_202612210830/verified.sha256)

[方案](../../../experiments/research/EXP-INV-741-等界面选址的调频损失.md) · [统计](../../../runs/20261221/EXP-INV-741_202612210830/metrics.json)
