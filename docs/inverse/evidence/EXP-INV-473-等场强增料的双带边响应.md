---
title: EXP-INV-473 等场强增料的双带边响应
summary: 第四带也出现超出一阶预测的邻接差异，固定两点净增宽区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-473
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等场强增料的双带边响应
dataset_scope: 464 的 78 对单点增料，固定原第三带峰和第四带谷，256 网格 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-473_202612201545
---

# 等场强增料的双带边响应

在原第三带峰位按能量匹配后，两邻增料使第三带平均多降 51.4，第四带在其原谷位平均也多降 11.5。固定峰谷的平均净增宽差为 39.9，双侧 97.5% 区间 [−40.0, 111.6]。50/78 组同向，未通过增宽判据。单位为归一化频率的百万分之一。

| 位置 | 第三带降幅 | 第四带降幅 | 第四带一阶预计降幅 | 两点净增宽 |
|---|---:|---:|---:|---:|
| 一邻 | 216.7 | 176.5 | 193.4 | 40.3 |
| 两邻 | 268.1 | 188.0 | 164.1 | 80.1 |

第四带初始能量未匹配，按原场预测两邻应少降 29.2，实算却多降 11.5。扣除一阶差后额外降幅为 40.8，双侧 97.5% 区间 [20.9, 67.3]，63/78 组同向。该项通过。下一步应同时估计两条带的响应，防止高估只压低第三带的收益。此处未重搜峰谷。

[逐例结果](../../../runs/20261220/EXP-INV-473_202612201545/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-473_202612201545/verified.sha256)

[方案](../../../experiments/research/EXP-INV-473-等场强增料的双带边响应.md) · [统计](../../../runs/20261220/EXP-INV-473_202612201545/metrics.json)
