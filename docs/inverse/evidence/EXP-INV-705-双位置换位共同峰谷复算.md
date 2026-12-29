---
title: EXP-INV-705 双位置换位共同峰谷复算
summary: 共同测点上 574974 的排序随分辨率翻转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-705
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 双位置换位共同峰谷复算
dataset_scope: 574974 的六臂与六个共同峰谷坐标
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-705_202612210654
---

# 双位置换位共同峰谷复算

第五臂减第四臂的带宽差在 MPB 分辨率 128、160、192、256 下为 −72.3、−188.8、+22.5、+52.8，单位为归一化频率的百万分之一。原测点最大复算偏差约 0.06 个单位。128 补点未翻转，最后两档同向且通过方向暂稳判据。分辨率足以影响这组选择，不能据此消除全区数值误差或认定为可靠增益。

[六臂复算](../../../runs/20261221/EXP-INV-705_202612210654/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-705_202612210654/verified.sha256)

[方案](../../../experiments/research/EXP-INV-705-双位置换位共同峰谷复算.md) · [统计](../../../runs/20261221/EXP-INV-705_202612210654/metrics.json)
