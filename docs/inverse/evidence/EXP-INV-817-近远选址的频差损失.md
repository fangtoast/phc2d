---
title: EXP-INV-817 近远选址的频差损失
summary: 两批增介质等接触第四带错序损失均减少超过 98%，该幅度限于局部二选一。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-817
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 近远选址的频差损失
dataset_scope: 783 和 807 两批已揭盲样本，按位置配对回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-817_202612211331
---

# 近远选址的频差损失

损失以归一化频率百万分之一计。增介质、等接触的第四带损失在 336 批从 64.65 降至 0.92，在 360 批从 70.05 降至 0.69。新批改对 186 次、改错 8 次。等界面第四带和等接触移除介质第三带的损失改善也在两批通过。

新批等界面移除介质第三带改对 24 次、改错 38 次，平均损失从 5.96 到 4.14，差的区间 [−1.46,8.23] 未排除零。两批均为事后回放。818 检查总量法的系统偏差。

[逐例](../../../runs/20261221/EXP-INV-817_202612211331/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-817_202612211331/verified.sha256)

[方案](../../../experiments/research/EXP-INV-817-近远选址的频差损失.md) · [统计](../../../runs/20261221/EXP-INV-817_202612211331/metrics.json)
