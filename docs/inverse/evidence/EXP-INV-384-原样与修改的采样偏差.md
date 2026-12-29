---
title: EXP-INV-384 原样与修改的采样偏差
summary: 只加密修改时有 11 次误保原样。原样按同一网格评分后误保归零，仍有一次选错修改。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-384
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 原样与修改的采样偏差
dataset_scope: 320 完整配对 26 个起点 208 个状态，342 已揭盲回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-384_202612200806
---

# 原样与修改的采样偏差

在 [342](EXP-INV-342-跨网格带边补点.md) 中，只提高修改方案的带边精度可能使原样在比较中占优。固定三个修改的评分，仅改变原样的波矢集合。下表为 208 次中未选中最大裕量的次数，括号内为误选原样的次数。

| 修改方案的补点方式 | 原样粗网格 | 原样再补两点 | 原样用全部候选点 | 原样用加密参考 |
|---|---:|---:|---:|---:|
| 同源 | 5（0） | 5（0） | 5（0） | 5（0） |
| 周期插值 | 8（8） | 2（1） | 1（0） | 1（0） |
| 学习修正 | 10（7） | 4（0） | 4（0） | 4（0） |
| 全部候选点 | 11（11） | 4（4） | 1（0） | 1（0） |

最后一行的平均裕量损失依次为 160.10、43.03、2.66、2.66 个归一化频率百万分之一。请求 48 的 64 像素 U 状态仍选错修改，损失 0.000554。原样的裕量高估从 0.005213 降为零仍无法消除该误差。11 次全消失的判据未通过。所有设置均命中 185 次。

该现象提示需要同时控制原样与修改的极值遗漏。补两点额外消耗预算，需在相同总测点数下重新分配后验证。样本已经揭盲，未测实际耗时。

[逐状态](../../../runs/20261220/EXP-INV-384_202612200806/paired.csv) · [核验](../../../runs/20261220/EXP-INV-384_202612200806/verified.sha256)

[方案](../../../experiments/research/EXP-INV-384-原样与修改的采样偏差.md) · [统计](../../../runs/20261220/EXP-INV-384_202612200806/metrics.json)
