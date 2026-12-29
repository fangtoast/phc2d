---
title: EXP-INV-567 原样补峰的候选重排
summary: 补入原样第三带峰后有17例改变选址，仅换峰与双峰选择完全相同
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-567
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 原样补峰的候选重排
dataset_scope: B3–B4 TE，561 的76个开发复用起点，每例六个候选
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-567_202612202147
---

# 原样补峰的候选重排

在 76 个起点中，37 个原样补峰位置与原测点相同。保持候选、权重及第四带测点不变，双峰学习改变了原学习的 17 次选择。按两个峰位和固定谷位实算，所选带宽距六候选最优的平均差从 45.4 降至 12.1（归一化频率百万分之一）。

| 对照 | 双峰学习的平均宽度增益 | 配对 98.75% 区间 |
|---|---:|---:|
| 原学习 | 33.3 | 9.3 至 65.7 |
| 双峰形状 | 69.1 | 40.7 至 101.9 |
| 双峰 493 | 28.7 | 13.0 至 47.6 |
| 双峰避让 | 39.6 | 18.3 至 64.9 |

四项通过局部比较。只替换峰位与同时保留两峰在全部起点选出同一修改，因此这批证据支持找准原样峰位的价值，无法证明保留旧峰另有收益。补峰使用原样密集扫描，成本更高。下一步在全区重新寻找修改后的极值，检查局部收益能否保留。

[逐例](../../../runs/20261220/EXP-INV-567_202612202147/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-567_202612202147/verified.sha256)

[方案](../../../experiments/research/EXP-INV-567-原样补峰的候选重排.md) · [统计](../../../runs/20261220/EXP-INV-567_202612202147/metrics.json)
