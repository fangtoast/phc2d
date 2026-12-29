---
title: EXP-INV-733 跨晶胞共享频移比例检验
summary: 跨晶胞共享一个比例即可降低大部分中心频移误差，当前晶胞信息仍有增益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-733
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨晶胞共享频移比例检验
dataset_scope: 64 个共享噪声组逐组留出，固定折外预测。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-733_202612210806
---

# 跨晶胞共享频移比例检验

只用其他组的预测估计比例，单一系数介于 0.88328 和 0.88427 之间。以归一化频率的百万分之一计，原始场能、单比例、分增减方向、再分带号、晶胞内平均校准的中心频移误差分别为 223.02、139.44、135.23、134.44、124.48，带宽变化误差分别为 324.82、215.66、212.16、212.91、198.21。

单比例相对原始场能的中心误差改善区间为 [75.97,91.11]。分方向继续改善，细分带号两项均未通过。晶胞内平均校准相对分方向分带号仍改善 [7.17,12.73] 和 [8.96,20.15]。区间按固定折外预测计算，未包含重估系数的变动。下一步比较锁定推荐的实算调频效果，检验比例能否用于新设计。

[逐例](../../../runs/20261221/EXP-INV-733_202612210806/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-733_202612210806/verified.sha256)

[方案](../../../experiments/research/EXP-INV-733-跨晶胞共享频移比例检验.md) · [统计](../../../runs/20261221/EXP-INV-733_202612210806/metrics.json)
