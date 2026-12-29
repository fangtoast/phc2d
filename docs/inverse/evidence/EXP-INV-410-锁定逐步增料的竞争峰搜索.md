---
title: EXP-INV-410 锁定逐步增料的竞争峰搜索
summary: 逐步锁定增料后平均宽度改善，四点正宽 28 例，未通过双对照
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-410
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 锁定逐步增料的竞争峰搜索
dataset_scope: 407 同批 71 个起点，八步四点有限元开发复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-410_202612201009
---

# 锁定逐步增料的竞争峰搜索

每一步先按当前结构的固定峰谷响应决定加几个块，再考虑竞争峰来选择位置。71 个起点中原有 1 例正宽保留，新增 27 例。平均有符号宽度仍为负。以归一化频率的百万分之一为单位，区间为按起点配对的 97.5% 自举区间。

| 策略 | 平均宽度 | 正宽数 | 选中状态平均新增像素 | 锁量法减该法 |
|---|---:|---:|---:|---:|
| 固定峰谷 | −653 | 29 | 44.17 | +173 [−48,412] |
| 自由联合 | −793 | 30 | 31.83 | +312 [88,551] |
| 逐步锁量 | −481 | 28 | 46.79 | — |

相对自由联合新增 1 例、丢失 3 例。平均宽度改善同时伴随更多增料，锁定同一步的数量未控制不同路径的累计用量。相对固定峰谷的平均差区间跨零，正宽数低于两种对照，预设条件未通过。

[409](EXP-INV-409-同状态竞争峰决策复核.md) 的单步选址收益未稳定转化为多步开隙。后续应在同一累计用量下比较路径并检查离临界点较近的结构。四点筛查不能替代全区验证。

[逐例](../../../runs/20261220/EXP-INV-410_202612201009/choices.csv) · [核验](../../../runs/20261220/EXP-INV-410_202612201009/verified.sha256)

[方案](../../../experiments/research/EXP-INV-410-锁定逐步增料的竞争峰搜索.md) · [统计](../../../runs/20261220/EXP-INV-410_202612201009/metrics.json)
