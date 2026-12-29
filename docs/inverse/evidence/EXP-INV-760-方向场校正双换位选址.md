---
title: EXP-INV-760 方向场校正双换位选址
summary: 方向校正降低双换位平均遗憾，仅相对场能总量通过预设比较。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-760
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 方向场校正双换位选址
dataset_scope: 702 的 120 个起点和 2514 种双换位，14 点有限元回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-760_202612210930
---

# 方向场校正双换位选址

固定两次换位，留一起点预测单一同向相邻接触的两带交互项。逐点线性、避开同向相邻、场能总量校正、方向场校正的平均遗憾依次为 16.98、22.82、20.89、9.37。单位为归一化频率的百万分之一。

方向校正相对前三种方法分别胜负 17/4、15/3、9/1，平均遗憾降幅的 98.33% 区间分别为 [−3.51,20.47]、[−2.70,31.14]、[1.73,26.21]。只支持相对总量的改善。校正覆盖 134 组新增和 103 组移除候选，尚未处理异向接触和多个接触并存。下一步检查大幅退步案例及独立起点迁移。

[逐例](../../../runs/20261221/EXP-INV-760_202612210930/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-760_202612210930/verified.sha256)

[方案](../../../experiments/research/EXP-INV-760-方向场校正双换位选址.md) · [统计](../../../runs/20261221/EXP-INV-760_202612210930/metrics.json)
