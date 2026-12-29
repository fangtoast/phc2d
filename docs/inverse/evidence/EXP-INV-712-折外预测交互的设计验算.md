---
title: EXP-INV-712 折外预测交互的设计验算
summary: 联合模型在有限元中胜线性叠加，未胜去局部几何对照。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-712
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 折外预测交互的设计验算
dataset_scope: 120 个已见起点，五折折外推荐。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-712_202612210713
---

# 折外预测交互的设计验算

三法均有 44 组正宽，开隙集合相同。联合模型对线性法更换 26 个选择，18 胜 8 负，平均带宽增加 0.00002400，97.5% 区间 [0.00000610,0.00005020]。相对保留距离和单次频移的模型更换 22 个选择，7 胜 15 负，平均差 −0.00000115，区间 [−0.00000765,0.00000528]。局部几何对设计的独立贡献未确认，须经 MPB 和新母系复核。

[逐例](../../../runs/20261221/EXP-INV-712_202612210713/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-712_202612210713/verified.sha256)

[方案](../../../experiments/research/EXP-INV-712-折外预测交互的设计验算.md) · [统计](../../../runs/20261221/EXP-INV-712_202612210713/metrics.json)
