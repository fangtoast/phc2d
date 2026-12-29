---
title: EXP-INV-201 带边重选压力测试
summary: 96 组中 5 组选择不同，有限元均支持重选。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-201
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 带边重选压力测试
dataset_scope: 48 个生成母系和 48 个 v51 母系，有限元
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-201_202612191626
---

# 带边重选压力测试

相对 [197](EXP-INV-197-临界母系带边重选.md) 的单处编辑，加入等面积双处交换后，96 组中 5 组选择不同。5 组的两种首选均为交换。分歧中 1 组来自生成，4 组来自 v51。按母体历史四点漏差排序，零漏差同分时沿用原数据顺序，来源内有顺序偏差。

5 组均已开隙，重选相对固定平均多 0.0641 个百分点，配对重采样区间为 0.0415 至 0.0827。五种选择中最优相对原样平均多 0.4336 个百分点，重选全部选中。另验 12 个首选一致的母系，压力项有 8 个换位，说明换位未必改变最佳选择。其余 79 组只筛选，未算子体。

M9 64 核 135 秒，69 个结构。WSL Ubuntu meep_env 检查输入、四点估计、选择、极值与统计。下一步用近等频组检验并做独立求解复核。

[方案](../../../experiments/research/EXP-INV-201-带边重选压力测试.md) · [筛选](../../../runs/20261219/EXP-INV-201_202612191626/screen.json) · [逐例](../../../runs/20261219/EXP-INV-201_202612191626/cases.csv) · [统计](../../../runs/20261219/EXP-INV-201_202612191626/metrics.json) · [核验](../../../runs/20261219/EXP-INV-201_202612191626/verification.log)
