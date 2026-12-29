---
title: EXP-INV-486 移峰续搜的全区复核
summary: 更新移峰位置在复核组十五例均增宽，111049 从闭隙转为保守正宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-486
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 移峰续搜的全区复核
dataset_scope: B3–B4 TE，482 的十五个移峰起点，全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-486_202612201618
---

# 移峰续搜的全区复核

30 个终点均通过数值检查。更新相对固定十三点的平均有符号宽度增加 0.001330，配对 95% 区间为 0.000895 至 0.001783。正宽由 6 增至 10，保守正宽由 6 增至 9，达到预设判据。

111049 从 −0.000408 变为 +0.002002，两端符号均超过各自误差扣减量。82982 更新后为保守正宽，但原符号未定。68381 仍闭隙，增宽方向与 FEM 相反，差值未超过两端误差。下一步检验峰值降低的来源。

[终点](../../../runs/20261220/EXP-INV-486_202612201618/design.csv) · [核验](../../../runs/20261220/EXP-INV-486_202612201618/design.sha256)

[方案](../../../experiments/research/EXP-INV-486-移峰续搜的全区复核.md) · [统计](../../../runs/20261220/EXP-INV-486_202612201618/metrics.json)
