---
title: EXP-INV-912 新查询波矢加密复验
summary: 半数噪声上的有效率优势从 7.29 降至 4.95 个百分点，加密区间跨零。
page_type: evidence
status: draft
audience: 光子晶体逆向设计研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-28
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-912
evidence_level: solver_replay
evidence_date: 2026-12-28
evidence_scope: 固定新查询样本的波矢敏感性分析
dataset_scope: 八个新频率，三个先验，每先验 32 个噪声，两种方法
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261228/EXP-INV-912_202612280247
---

# 加密波矢网格会改变多少有效解

**在相同 768 对候选上，29 波相对 CNN 的有效率优势从 +7.29 降至 +4.95 个百分点。** 加密后的配对 95% 区间跨零。B1–B2 从 +4.17 变为 −2.08 个百分点。其余带对仍为正。[逐带结果](../../../runs/20261228/EXP-INV-912_202612280247/metrics.json)

|r=64 基准与复核|29 波有效 /768|CNN 有效 /768|有效率差，百分点|配对 95% 区间|
|---|---:|---:|---:|---|
|9×9|439|383|+7.29|[1.56, 13.02]|
|15×15|398|360|+4.95|[−0.52, 10.55]|
|两网格并集|397|356|+5.34|[−0.13, 11.07]|

从 9×9 换到 15×15，29 波有 47 例物理判定翻转，CNN 有 32 例。考虑双相孤点后，前者失去 42 个有效解、新增 1 个，后者失去 27 个、新增 4 个。两个网格非嵌套，合并极值可以消除只在单一网格新增的命中。[逐例结果](../../../runs/20261228/EXP-INV-912_202612280247/history.csv)

这是看到 [909 抽验](EXP-INV-909-冻结查询数值复核.md)后追加的敏感性检查。按先验无放回抽取一半噪声，八个频率和两种方法共享索引。原始子集差值已经低于 [908 全集](EXP-INV-908-八个冻结频率比较.md) 的 +9.70，因此补齐剩余候选可区分抽样和网格影响。[设计](../../../experiments/research/EXP-INV-912-新查询波矢加密复验.md)

M9 按先验分三片，每片 64 个进程，去重后复用 39 个加密结果，新增 1,468 次求解，共 12.89 核时。WSL Ubuntu meep_env [复算 12 例](../../../runs/20261228/EXP-INV-912_202612280247/results.json)，带边一致。
