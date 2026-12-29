---
title: EXP-INV-411 累计增料上限复算
summary: 八档增料上限下联合方法平均宽度更高，放宽至 64 像素时优势消失
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-411
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 累计增料上限复算
dataset_scope: 71 个起点三条路径，八档用量上限，四点有限元开发回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-411_202612201013
---

# 累计增料上限复算

[407](EXP-INV-407-方向与竞争峰多步开隙.md) 与 [410](EXP-INV-410-锁定逐步增料的竞争峰搜索.md) 各路径按累计增料上限截取，128 网格选状态，192 网格复算。八档等权，先按起点汇总再配对重抽样。自由联合相对固定峰谷的平均有符号宽度差为 +334，97.5% 区间 [170,509]，相对逐步锁量为 +280 [165,401]，单位均为归一化频率的百万分之一。正宽次数分别为自由联合 169、固定 151、锁量 148，含重复结构。两项开发比较均通过。

| 上限（像素） | 固定峰谷正宽 | 自由联合正宽 | 逐步锁量正宽 | 联合减固定平均宽度 |
|---|---:|---:|---:|---:|
| 8 | 3 | 4 | 4 | +387 |
| 16 | 9 | 8 | 9 | +492 |
| 24 | 17 | 20 | 16 | +591 |
| 32 | 19 | 21 | 18 | +586 |
| 40 | 22 | 27 | 21 | +364 |
| 48 | 25 | 29 | 25 | +337 |
| 56 | 27 | 30 | 27 | +51 |
| 64 | 29 | 30 | 28 | −139 |

放宽至 64 像素时，自由联合的平均宽度也低于逐步锁量。相同上限允许实际用量不同。结果支持在限制结构改动量时检验联合选址，尚未证明同用量下或全区的优势。各档沿用已有路径，粗网格趋势已知。下一步应在新起点上预先固定上限并做全区验证。

[各档状态与用量](../../../runs/20261220/EXP-INV-411_202612201013/choices.csv) · [核验](../../../runs/20261220/EXP-INV-411_202612201013/verified.sha256)

[方案](../../../experiments/research/EXP-INV-411-累计增料上限复算.md) · [统计](../../../runs/20261220/EXP-INV-411_202612201013/metrics.json)
