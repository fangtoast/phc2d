---
title: EXP-INV-780 原样场方向选址锁定
summary: 已冻结 384 个原样的四组选择，方向项改变了部分选址。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-780
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 原样场方向选址锁定
dataset_scope: 740 原样几何与场，沿用已知十点候选。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-780_202612211048
---

# 原样场方向选址锁定

在 779 的全区结果回传前锁定选择。对照共享共边系数，方向项在扩隙、调频、覆盖三项分别改变了 88、106、86 个选择。共享项复现 744 调频选择。选择阶段无需当前候选的改后响应，模型拟合仍依赖历史干预数据。改选数量只说明方法有差异。由 781 核验全区效果。

[逐例](../../../runs/20261221/EXP-INV-780_202612211048/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-780_202612211048/verified.sha256)

[方案](../../../experiments/research/EXP-INV-780-原样场方向选址锁定.md) · [统计](../../../runs/20261221/EXP-INV-780_202612211048/metrics.json)
