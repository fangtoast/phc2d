---
title: EXP-INV-869 跨位置回退新组复核
summary: 先实算短步再预警闭隙，未稳定优于已有条件回退。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-869
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 跨位置回退新组复核
dataset_scope: 852 的 361 个共同有效起点，复用同组 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-869_202612212336
---

# 跨位置回退新组复核

长短方案在 251 个起点不同。能量差触发 5 次回退，方向模型差触发 3 次。两者标称开隙均为 226 个，调准均为 66 个，已有条件回退分别为 229、67 个。

数值内缩后两种新规则开隙分别为 224 和 223 个，调准均为 65 个，比已有条件回退多保留 378 号。标称下两者都少调准 275 号。四项开隙率比较均未通过。新规则还需要先取得短步带宽，暂不据此增加求解。后续重点检查近闭隙样本在数值误差下的判断变化。

[逐例](../../../runs/20261221/EXP-INV-869_202612212336/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-869_202612212336/verified.sha256)

[方案](../../../experiments/research/EXP-INV-869-跨位置回退新组复核.md) · [统计](../../../runs/20261221/EXP-INV-869_202612212336/metrics.json)
