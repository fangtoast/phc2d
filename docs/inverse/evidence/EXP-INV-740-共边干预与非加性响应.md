---
title: EXP-INV-740 共边干预与非加性响应
summary: 固定三点后，第四点与其一共边时的有向非加性响应平均弱于远点，等界面匹配下仍成立。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-740
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 共边干预与非加性响应
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，384 个已见生成起点，原样五峰五谷的有限元回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-740_202612210825
---

# 共边干预与非加性响应

按增加和移除分别得到 384 对干预。第三、四带等异相接触数远点减近点的有向交互差，在增加时为 95.26、94.57，移除时为 177.37、176.15。等界面变化远点减近点分别为 97.02、96.84 和 178.21、179.13。单位为归一化频率的百万分之一。

等界面组合再扣除场能一阶预测差，增加为 117.77、133.97，移除为 180.27、191.07。十二项 99.5833% 区间下界均为正。局部场仍有匹配差异，平均差不代表每个方向都削弱，也不能据此断言带隙缩小。762 与 764 检查方向作用。

[逐例](../../../runs/20261221/EXP-INV-740_202612210825/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-740_202612210825/verified.sha256)

[方案](../../../experiments/research/EXP-INV-740-共边干预与非加性响应.md) · [统计](../../../runs/20261221/EXP-INV-740_202612210825/metrics.json)
