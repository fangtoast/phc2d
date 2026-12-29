---
title: EXP-INV-244 新母系八点选址
summary: 16 个预留母系共 32 轮，前二各查四点和前四各查两点均选中四点最优。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-244
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 新母系八点选址
dataset_scope: 242 的 16 个预留母系，512 种等面积交换
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-244_202612192144
---

# 新母系八点选址

32 轮中两种八点分配全部选中四点 FEM 最优，平均遗憾均为零，母系配对差区间为 [0, 0]。当前样本无法区分两种策略。输入还包含共享的单侧编辑谱，八点仅为追加的组合查询。

事后检查发现 9 轮原样最优，20 轮预测首名编辑最优，3 轮第二名编辑最优。逐点合成直接选择错 4 次，两种查询都纠正了这些错误。直接相加带宽错 3 次。没有一轮需要从预测第三名及以后找出最优编辑，不能据此判断更宽的查询是否有益。

两种推荐合并为 30 个结构，交 [246](../../../experiments/research/EXP-INV-246-预留编辑与覆盖全区验证.md) 复核。M9 用时 103 秒，共 0.229 核时。

[方案](../../../experiments/research/EXP-INV-244-新母系八点选址.md) · [逐例](../../../runs/20261219/EXP-INV-244_202612192144/cases.csv) · [排名诊断](../../../runs/20261219/EXP-INV-244_202612192144/diagnostic.csv) · [统计](../../../runs/20261219/EXP-INV-244_202612192144/metrics.json) · [核验](../../../runs/20261219/EXP-INV-244_202612192144/verification.log)
