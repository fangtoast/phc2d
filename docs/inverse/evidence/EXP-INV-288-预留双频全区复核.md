---
title: EXP-INV-288 预留双频全区复核
summary: 27 个完整起点复现了交换在 0.44 比 0.49 收益较大的现象，另有 5 个起点未决。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-288
evidence_level: physical_validation
evidence_date: 2026-12-20
evidence_scope: 预留双频全区复核
dataset_scope: 287 的 32 个预留起点，双频 128 次推荐，127 个不同结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-288_202612200101
---

# 预留双频全区复核

在两种目标和两种策略都可判的 27 个起点上，允许等量交换的策略在 0.44 获得更大的覆盖相对带宽增益。名义与保守判据均通过[预设比较](../../../experiments/research/EXP-INV-288-预留双频全区复核.md)，与[上一批](EXP-INV-282-交叉频率全区验证.md)方向一致。

| 口径 | 0.44 完整 / 禁交换 | 0.49 完整 / 禁交换 | 两目标增益差及 95% 配对区间 |
|---|---|---|---|
| 名义 | 0.12235 / 0.08770 | 0.13880 / 0.13106 | 0.02690 [0.00682, 0.04924] |
| 保守 | 0.12235 / 0.08159 | 0.13880 / 0.13106 | 0.03302 [0.01070, 0.05800] |

得分在未覆盖时记零。名义口径下，0.44 新增 5 个覆盖且无损失，0.49 没有新增且损失 1 个。增益差衡量两种搜索策略的相对表现，不能据此判断频率越低越适合交换。[289 交叉评分](EXP-INV-289-双频收益拆分.md)检查目标改变的影响。

127 个全区复算结构中 121 个通过数值检查，4 个采样差、2 个分辨率差超限。起点 38、52、59、60、62 未进入主比较。结论限于本批完整配对，不将未决当作失败。

[全区结果](../../../runs/20261220/EXP-INV-288_202612200101/results.json) · [逐起点](../../../runs/20261220/EXP-INV-288_202612200101/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-288_202612200101/metrics.json)
