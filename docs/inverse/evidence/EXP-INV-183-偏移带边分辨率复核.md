---
title: EXP-INV-183 偏移带边分辨率复核
summary: 三档分辨率均复现带边偏移，774 的超容差幅度接近阈值。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-183
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 偏移带边分辨率复核
dataset_scope: 三个反例和三个最近对照，各十个波矢与三档分辨率
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-183_202612191457
---

# 偏移带边分辨率复核

三个固定偏移点在 192、256、320 下均比常用参考点给出更极端的带边。表中正值代表 B3 更高或 B4 更低。对照用各自的参考点和对应案例相同的偏移坐标。

| 索引 | 192 | 256 | 320 | 320 最近对照的差值 | 320 直接间隔比 |
|---|---:|---:|---:|---:|---:|
| 206 | 0.0085604 | 0.0085649 | 0.0085676 | −0.0131438 | 6.33% |
| 774 | 0.0005161 | 0.0005127 | 0.0005082 | −0.0843580 | 21.14% |
| 776 | 0.0022045 | 0.0022013 | 0.0021997 | −0.0341274 | 23.29% |

774 偏移同向，但三档跨度约 0.0000079，与末档超过门槛的 0.0000082 接近。保留临界判定。776 轴向邻点还能改善约 0.000005。这里仅比较固定位置，不能确定连续极值坐标。206 仍为闭隙例，局部间隔缩小不能推出全局开隙。

M9 先试算四片，耗时约 35 至 48 秒。复核后对其余十四片并行求解，共分配约 0.901 核时。WSL Ubuntu 的 meep_env 核验摘要和 18 片频谱，反向波矢差异小于 0.00001。后续分解中点和间隔变化。

[方案](../../../experiments/research/EXP-INV-183-偏移带边分辨率复核.md) · [明细](../../../runs/20261219/EXP-INV-183_202612191457/summary.csv) · [核验](../../../runs/20261219/EXP-INV-183_202612191457/fullverify.log)
