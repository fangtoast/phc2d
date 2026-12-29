---
title: EXP-INV-243 独立三任务全区验证
summary: 扩隙和调频优于原样，重选相对固定、校准相对未校准的优势均未通过同时校正。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-243
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 独立三任务全区验证
dataset_scope: 242 冻结的 16 个预留母系，243 全区 MPB 结果
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-243_202612192141
---

# 独立三任务全区验证

16 个预留母系的 245 个不同结构中，238 个通过采样和分辨率双门，7 个未决。全区有限网格及局部加密共核验 523355 个波矢条目。统计单位为母系。下表为名义配对收益，正值有利，区间按冻结的 31 项比较同时校正。

| 任务和比较 | 可比母系 | 平均收益 | 同时区间 |
|---|---:|---:|---:|
| 相对带隙，重选对原样 | 16 | 0.020280 | [0.012320, 0.027375] |
| 相对带隙，重选对固定 | 16 | 0.003641 | [−0.000418, 0.010103] |
| 中心误差下降，重选对固定 | 13 | −0.000217 | [−0.001241, 0.000305] |
| 中心误差下降，双更新校准对原样 | 14 | 0.046448 | [0.031603, 0.057141] |
| 中心误差下降，双更新校准对未校准 | 14 | 0.000133 | [−0.000030, 0.000335] |
| 覆盖评分，重选对原样 | 15 | 0.008920 | [0, 0.024219] |
| 覆盖评分，重选对固定 | 14 | 0 | [0, 0] |

重选扩隙后 16 个开隙，原样 15 个。双更新校准调频有 14 个开隙、9 个中心命中，另有 1 个未决。覆盖任务重选与固定各有 13 个开隙、3 个覆盖。保守评价仍支持扩隙和调频相对原样的收益。中心误差仅比较双方开隙者。后续拆解带边竞争与面积效应，并用多步编辑检验覆盖。

[方案](../../../experiments/research/EXP-INV-243-独立三任务全区验证.md) · [统计](../../../runs/20261219/EXP-INV-243_202612192141/design_metrics.json) · [逐例](../../../runs/20261219/EXP-INV-243_202612192141/design_cases.csv) · [核验](../../../runs/20261219/EXP-INV-243_202612192141/check_design.log)
