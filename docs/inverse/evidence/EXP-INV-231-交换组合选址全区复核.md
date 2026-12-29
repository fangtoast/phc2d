---
title: EXP-INV-231 交换组合选址全区复核
summary: 全区复核中两法各开隙 31 组，八处分歧各胜四次，母系 16 的四点排序反转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-231
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 交换组合选址全区复核
dataset_scope: 230 的 32 个开发母系
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-231_202612192052
---

# 交换组合选址全区复核

逐点合成与直接叠加各在 31/32 组开隙。所有成对结果均通过数值双门。两法选址不同的八组各胜四次，逐点法减直接法的平均有符号带宽差为 −0.0000376，配对自助法 95% 区间为 [−0.0002731, 0.0001725]，尚无稳定优势。

母系 16 在同一 MPB 谱上只看四点时，直接法以 0.006411 对 0.005448 领先。两侧带边均落在四点外，直接法的带宽高估 0.002276，逐点法高估 0.000660。全区带宽变为 0.004135 对 0.004787，优劣反转。母系 29 两法四点均抓住极值，逐点法仍落后 0.000651。后续应区分漏掉极值与选址本身的损失。仅复核入选结构，无法判断所有候选中的最优解。

[方案](../../../experiments/research/EXP-INV-231-交换组合选址全区复核.md) · [逐例](../../../runs/20261219/EXP-INV-231_202612192052/cases.csv) · [统计](../../../runs/20261219/EXP-INV-231_202612192052/metrics.json) · [核验](../../../runs/20261219/EXP-INV-231_202612192052/verification.log)
