---
title: EXP-INV-259 独立轴向补点验证
summary: 轴向补点将带边超限从均匀方案的 40 个降至 22 个，虚假覆盖从 4 个降至零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-259
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 独立轴向补点验证
dataset_scope: 242 冻结的 16 个预留母系，243 全区 MPB 结果
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-259_202612192228
---

# 独立轴向补点验证

相同 44 点预算下，均匀、四轮、轴向、对角线的超限数为 40、33、22、34，平均裕量高估为 0.000572、0.000282、0.000182、0.000224。轴向相对均匀修正 4 个母系的 18 例，相对四轮修正 3 个母系的 11 例，均无新增超限。轴向仍有 2 次虚假开隙。收益集中于少数母系，继续检查双方向的误差分布。

[方案](../../../experiments/research/EXP-INV-259-独立轴向补点验证.md) · [统计](../../../runs/20261219/EXP-INV-259_202612192228/comparison.json) · [逐例](../../../runs/20261219/EXP-INV-259_202612192228/cases.csv) · [核验](../../../runs/20261219/EXP-INV-259_202612192228/verification.log)
