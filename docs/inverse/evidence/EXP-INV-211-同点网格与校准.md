---
title: EXP-INV-211 同点网格与校准
summary: 65 个掩膜加密后均更接近 MPB，留母系校准进一步降低中心预测误差。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-211
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 同点网格与校准
dataset_scope: 210 的 65 个掩膜，18 个开发母系
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-211_202612191751
---

# 同点网格与校准

**同一掩膜、相同四点下，FEM 网格加密解释了部分频差。** 以 MPB 192 为参照，65 个不同掩膜的平均中心绝对差从 128 档的 0.000527 降至 192 档的 0.000310、256 档的 0.000218。两档加密均有 65/65 优于 128，换 MPB 160 结论相同。256 档上下带边平均仍高 0.000221、0.000214，尚不能确定连续极限。

每次排除一个母系，按其他 17 个母系的均差修正该组预测。按 72 个推荐等权，FEM 128 对 MPB 192 的中心平均绝对差从 0.000512 降至 0.000145。冻结场从 0.000516 降至 0.000132，全更新从 0.000514 降至 0.000160。对 MPB 160 单独估计校准量也有改善。选中结构尚未改变，另见 [212 设计验证](EXP-INV-212-留母系调频选步.md)。

[方案](../../../experiments/research/EXP-INV-211-同点网格与校准.md) · [逐例](../../../runs/20261219/EXP-INV-211_202612191751/cases.csv) · [统计](../../../runs/20261219/EXP-INV-211_202612191751/metrics.json) · [核验](../../../runs/20261219/EXP-INV-211_202612191751/verification.log)
