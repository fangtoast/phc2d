---
title: EXP-INV-435 双向调节开隙全区复核
summary: 等面积交换在十四个共同有效起点均改善两侧带边，自由法未胜出
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-435
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双向调节开隙全区复核
dataset_scope: 15 个标记起点、四法各 15 个终点，全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-435_202612201138
---

# 双向调节开隙全区复核

14 号只增终点未通过数值检查。其余 14 个共同有效起点中，只增、只减、等面积交换、方向自由的保守新增开隙数依次为 2、2、3、3，两带边同时改善数为 0、0、14、10。自由法相对交换的平均宽度差为 −0.000425，98.33% 区间 [−0.001225, 0.000128]，整体优势未通过。

单看交换，15 个终点均有效。[有限点](EXP-INV-434-双向调节竞争带边开隙.md) 的 7 个正宽中，5、9、14、30 号全区仍为保守正宽。7 号全区宽度 −0.000386，超过误差预算的负向幅度。17、29 号虽为负值，幅度在误差预算内。14 号只计入交换单臂结果。下一步在独立起点检验双带边移动与实际开隙。

[逐例](../../../runs/20261220/EXP-INV-435_202612201138/design.csv) · [校验](../../../runs/20261220/EXP-INV-435_202612201138/design.sha256)

[方案](../../../experiments/research/EXP-INV-435-双向调节开隙全区复核.md) · [统计](../../../runs/20261220/EXP-INV-435_202612201138/metrics.json)
