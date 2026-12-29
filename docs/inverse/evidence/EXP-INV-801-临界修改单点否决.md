---
title: EXP-INV-801 临界修改单点否决
summary: 两批回放只需检查 11 个临界修改，较紧一侧拦下三次失效，另一侧未拦下。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-801
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 临界修改单点否决
dataset_scope: 旧组 384 个与新噪声 336 个起点，单点回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-801_202612211238
---

# 临界修改单点否决

方向法与经验保护在旧组分歧 6 次、新组 5 次。各检查预测余量较小一侧的原极值点，仅在该点已不覆盖时回退。旧组保留 165 个覆盖，新组保留 138 个，两批原命中损失均为零。查另一侧则为 163、137 个。

未覆盖计零的相对带宽均值，旧组从保护法 2.57584% 到 2.57677%，新组从 2.43100% 到 2.43442%。检查只对当前样本中的失效有效，不能保证未测点不失效。旧组参与阈值设定，新组已知 154 号失效。需用新组检验并单独记录额外求解成本。

[逐例](../../../runs/20261221/EXP-INV-801_202612211238/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-801_202612211238/verified.sha256)

[方案](../../../experiments/research/EXP-INV-801-临界修改单点否决.md) · [统计](../../../runs/20261221/EXP-INV-801_202612211238/metrics.json)
