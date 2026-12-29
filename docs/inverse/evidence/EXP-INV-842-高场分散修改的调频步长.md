---
title: EXP-INV-842 高场分散修改的调频步长
summary: 六档自由选址调准 83 个，固定路径调准 84 个，均比四八联合少保留带隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-842
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 高场分散修改的调频步长
dataset_scope: 360 个开发起点，1437 个新增掩膜的全区有限元验证。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-842_202612211747
---

# 高场分散修改的调频步长

方向法四八联合、固定 12、16、20、24 点、六档重选位置、总量法六档、方向法沿四点路径的调准数依次为 45、49、53、47、50、83、78、84。开隙数为 249、249、250、241、240、241、241、246。六档重选位置在 0.44 和 0.49 分别调准 47、36 个，保留原四八联合的全部 45 个达标起点，但丢掉 9 个原有带隙，只新增 1 个。

在与四八联合共同开隙的 240 个起点上，平均中心绝对误差下降 0.001957。开隙数退步，未通过。六档重选对固定 20、24 及六档总量法通过，对固定路径未通过。相对总量法多调准 5 个，幅度选择带来的增量更大。不能据此宣称重选位置更优。M9 合计 308.25 核时。下一步检查窄隙风险。

[逐例](../../../runs/20261221/EXP-INV-842_202612211747/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-842_202612211747/verified.sha256)

[方案](../../../experiments/research/EXP-INV-842-高场分散修改的调频步长.md) · [统计](../../../runs/20261221/EXP-INV-842_202612211747/metrics.json)
