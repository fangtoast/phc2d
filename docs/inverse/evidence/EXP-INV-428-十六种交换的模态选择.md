---
title: EXP-INV-428 十六种交换的模态选择
summary: 扩大交换候选池改善四点带隙，投影相对逐点相加的优势未过门槛
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-428
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 十六种交换的模态选择
dataset_scope: 427 前 48 个独立起点，TE B3–B4，四点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-428_202612201110
---

# 十六种交换的模态选择

同样使用模态投影，将四种交换扩至十六种，改善原样的起点从 31/48 增到 44/48，其余保留原样。192 网格四点复算的平均绝对带隙增量为 715.70 × 10⁻⁶，配对 97.5% 区间 [505.30, 948.66] × 10⁻⁶。两组均选中各自池内全部 48 个最优动作（含原样）。扩大候选池需要更多单向场求解。

同为十六种交换，逐点相加和近端修正均选对 45/48，也都改善 44 例。投影相对逐点相加平均只多得 1.03 × 10⁻⁶，区间 [0, 2.55] × 10⁻⁶，未通过第二项比较。当前支持扩大备选范围，投影的额外决策价值仍待确认。

[429](../../../experiments/research/EXP-INV-429-十六种交换选址全区复核.md) 用全区 MPB 检查所选结构的宽度与数值可靠性。四点结果不能排除区内其他极值。

[逐例选择](../../../runs/20261220/EXP-INV-428_202612201110/choices.csv) · [核验](../../../runs/20261220/EXP-INV-428_202612201110/verified.sha256)

[方案](../../../experiments/research/EXP-INV-428-十六种交换的模态选择.md) · [统计](../../../runs/20261220/EXP-INV-428_202612201110/metrics.json)
