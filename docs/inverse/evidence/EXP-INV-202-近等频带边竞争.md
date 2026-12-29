---
title: EXP-INV-202 近等频带边竞争
summary: 32 个近等频母系有 7 次分歧，有限元在 6 次中支持重选。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-202
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 近等频带边竞争
dataset_scope: 29 个 v51 和 3 个自由生成母系，有限元
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-202_202612191628
---

# 近等频带边竞争

在 [201](EXP-INV-201-带边重选压力测试.md) 之外，按母谱四点前两名频差筛出的 32 组中有 7 组分歧。重选 6 胜，1071 退步 0.0022 个百分点。平均多 0.1117 个百分点，配对区间 0.0315 至 0.2132。五种选择中最优相对原样平均多 0.3533 个百分点，重选平均损失 0.00031 个百分点，固定损失 0.1120 个百分点。两种首选均有 6 个正带隙，没有新增开隙。

另验 12 个一致母系，压力项全部换位。13 个一致母系未求解子体。筛选偏向 v51，分歧只有一个生成母体。需看独立求解是否支持相同结论。

M9 64 核 90 秒，83 个结构。提交清单漏写 201 筛选表的摘要，事后与 201 回传及远端逐字节哈希核对一致，保留原清单和补全版。WSL Ubuntu meep_env 复核选择、网格和统计。

[方案](../../../experiments/research/EXP-INV-202-近等频带边竞争.md) · [筛选](../../../runs/20261219/EXP-INV-202_202612191628/screen.json) · [逐例](../../../runs/20261219/EXP-INV-202_202612191628/cases.csv) · [统计](../../../runs/20261219/EXP-INV-202_202612191628/metrics.json) · [核验](../../../runs/20261219/EXP-INV-202_202612191628/verification.log)
