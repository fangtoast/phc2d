---
title: EXP-INV-909 冻结查询数值复核
summary: 15×15 网格使随机组 5/64、临界组 8/64 的物理命中判定改变。
page_type: evidence
status: draft
audience: 光子晶体逆向设计研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-28
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-909
evidence_level: solver_replay
evidence_date: 2026-12-28
evidence_scope: 同一结构分别加密实空间和波矢网格
dataset_scope: 八个新目标，随机和临界各 16 组配对，每组四法
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261228/EXP-INV-909_202612280228
---

# 新查询对分辨率和波矢网格有多敏感

**波矢加密改变了随机组 5/64 个物理命中判断，其中 4 个有效解失效。** 实空间分辨率翻倍时随机组无翻转，临界组有 7 例。29 波在各组保持最高有效数。每种方法每组只有 16 个候选，需要扩大波矢复核才能判断总体差异。[指标](../../../runs/20261228/EXP-INV-909_202612280228/metrics.json) · [设计](../../../experiments/research/EXP-INV-909-冻结查询数值复核.md)

|分组|分辨率与网格|物理翻转 /64|无引导有效|HO-Tri 有效|CNN 有效|29 波有效|
|---|---|---:|---:|---:|---:|---:|
|随机|64，9×9|—|4|7|7|10|
|随机|128，9×9|0|4|7|7|10|
|随机|64，15×15|5|4|5|6|9|
|临界|64，9×9|—|1|5|4|9|
|临界|128，9×9|7|1|5|3|10|
|临界|64，15×15|8|0|4|0|7|

[908](EXP-INV-908-八个冻结频率比较.md) 每目标按先验与噪声组合随机抽两组，另从剩余组合选择 CNN 或 29 波最靠近带边的两组。四法全部保留。临界组的选择偏向物理余量接近零的样本，不能用于推算总体翻转率。临界组提高分辨率时，有效命中增加与减少各 3 个，抵消后总数不变。[逐例带边](../../../runs/20261228/EXP-INV-909_202612280228/history.csv)

两套居中波矢网格非嵌套。合并 r=64 的两组极值后，本批有效计数与 15×15 一致。最大带边绝对变化为 0.0111。加密实空间和加密波矢分别进行，仍缺连续布里渊区保证。M9 使用 48 个单线程进程，128 条候选记录对应 126 个不同掩膜。WSL Ubuntu meep_env [抽验四次加密求解](../../../runs/20261228/EXP-INV-909_202612280228/results.json)，带边一致。
