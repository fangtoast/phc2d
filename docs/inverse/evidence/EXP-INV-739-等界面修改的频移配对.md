---
title: EXP-INV-739 等界面修改的频移配对
summary: 同晶胞等界面配对中，共边较少的一侧平均有效频移比例更高。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-739
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 等界面修改的频移配对
dataset_scope: 347 个生成起点的 1175 对修改，64 个噪声组。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-739_202612210823
---

# 等界面修改的频移配对

按晶胞等权，在增加介质的 611 对中，每少一条共边，第三、四带实算频移对场能预测的投影比例平均高 0.0293、0.0737。移除介质的 564 对为 0.1028、0.1016。四个区间下界均为正。这里比较响应比例，不能直接推出绝对带隙更大。

相对只看总界面改变，738 共享斜率模型使配对中心频移差的平均绝对误差降低 0.00004836，按修改后中心距目标的远近排序，正确率提高 2.45 个百分点，区间 [0.17,4.76] 个百分点。只在原十个波矢上评价。两侧修改位置仍有差别，740 固定三个位置并扣除单点响应。

[逐例](../../../runs/20261221/EXP-INV-739_202612210823/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-739_202612210823/verified.sha256)

[方案](../../../experiments/research/EXP-INV-739-等界面修改的频移配对.md) · [统计](../../../runs/20261221/EXP-INV-739_202612210823/metrics.json)
