---
title: EXP-INV-735 边界接触与实算频移比例
summary: 四像素组内共边和组外介质接触边数改善同来源留组频移预测。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-735
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 边界接触与实算频移比例
dataset_scope: 384 个生成起点，4608 个四像素组，按共享噪声组留出。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-735_202612210815
---

# 边界接触与实算频移比例

分方向、分带号拟合，先控制原始场能预测幅值和目标频率，再依次加入修改像素之间的共边数、修改像素与组外介质的接触边数。三次预测的五点平均误差为 111.04、95.44、91.33，中心误差为 129.33、108.88、102.59，带宽误差为 204.15、178.79、172.11，单位为归一化频率的百万分之一。两项几何特征各自加入时，三种误差的改善区间下界均为正。

实算与原场能预测的绝对频移总量比在增加介质时第三、四带分别为 0.876、0.838，移除介质时分别为 0.907、0.865。733 的共享比例来自几何表预测。此处四个比例直接使用有限元标签，不能据此认定统一常数。

控制其他变量后的组内共边系数在四类拟合中均为负，组外介质接触系数在增加时为正、移除时为负。共边数和接触边数相互关联，且候选经场能预选。仍需在独立晶胞上做匹配干预。736 检验这些折外预测能否改善组合调频。

[逐例](../../../runs/20261221/EXP-INV-735_202612210815/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-735_202612210815/verified.sha256)

[方案](../../../experiments/research/EXP-INV-735-边界接触与实算频移比例.md) · [统计](../../../runs/20261221/EXP-INV-735_202612210815/metrics.json)
