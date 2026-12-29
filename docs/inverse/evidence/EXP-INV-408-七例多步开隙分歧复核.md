---
title: EXP-INV-408 七例多步开隙分歧复核
summary: 七个分歧起点中联合保守开隙两例，固定一例，三例存在区内漏峰
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-408
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 七例多步开隙分歧复核
dataset_scope: 407 四点判断相异的全部七个起点，21 个结构全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-408_202612201004
---

# 七例多步开隙分歧复核

七个原样全区均无带隙。固定峰谷法在 41 号保守开隙，联合在 32、44 号保守开隙，59 号仅名义正宽。40 号联合终点未通过误差门槛。按两法四点分歧选样，不能用开隙计数判断总体优劣。

| 起点 | 原样全区宽度 | 固定峰谷 | 联合 | 原样四点漏掉的第三带峰高 |
|---|---:|---:|---:|---:|
| 21 | −8017 | −9996 | −7656 | 2071 |
| 32 | −3753 | −273 | 343 | 0 |
| 40 | −9811 | −5416 | 未决 | 5760 |
| 41 | −8273 | 658 | −629 | 0 |
| 44 | −7726 | −1272 | 1873 | <1 |
| 56 | −15522 | −11075 | −10354 | 10507 |
| 59 | −2272 | −200 | 58 | 0 |

单位为归一化频率的百万分之一。59 号联合宽度低于保守阈值 97。21、40、56 原样已有区内峰，四点未捕捉。以 56 号为例，联合终点同一 MPB 频谱的四点宽度为 +234，但第三带在 (−0.165, −0.090) 处高出 10588，全区宽度变为 −10354。[419](../../../experiments/research/EXP-INV-419-区内竞争峰引导开隙.md) 在新起点上检验利用原样峰位指导选址。

[逐例](../../../runs/20261220/EXP-INV-408_202612201004/design.csv) · [极值](../../../runs/20261220/EXP-INV-408_202612201004/edges.csv) · [核验](../../../runs/20261220/EXP-INV-408_202612201004/edge.sha256)

[方案](../../../experiments/research/EXP-INV-408-七例多步开隙分歧复核.md) · [统计](../../../runs/20261220/EXP-INV-408_202612201004/metrics.json)
