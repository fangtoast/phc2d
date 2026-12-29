---
title: EXP-INV-266 竞争损失幅度校准
summary: 分侧缩放降低预测误差，却使平均选中带宽下降。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-266
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 竞争损失幅度校准
dataset_scope: 217 的 32 个训练母系及 243 已揭盲的 16 个评价母系
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-266_202612192303
---

# 竞争损失幅度校准

用 498 个训练编辑中的 479 个可判项拟合，下侧系数 0.3337、上侧 0.2764。评价集 222 个可判编辑中，最大损失平均绝对误差由 0.004378 降至 0.001782，检出由 62/76 降至 60/76，误报由 16 降至 15。固定锚点误差为 0.002294，检出与误报均为零。

16 组推荐全部可判。固定、未校准、校准的平均有符号带宽为 0.016199、0.021391、0.017504，平均相对带隙为 3.586%、4.297%、3.874%。校准后母系 40 从 0.00412 开隙转为 −0.02400 闭隙。缩小损失同时保留原锚收益估计，会使高估原锚收益的编辑更有机会入选。下一步联合学习两项的相对权重。

[方案](../../../experiments/research/EXP-INV-266-竞争损失幅度校准.md) · [系数](../../../runs/20261219/EXP-INV-266_202612192303/weights.json) · [统计](../../../runs/20261219/EXP-INV-266_202612192303/metrics.json) · [推荐](../../../runs/20261219/EXP-INV-266_202612192303/choices.csv) · [核验](../../../runs/20261219/EXP-INV-266_202612192303/verification.log)
