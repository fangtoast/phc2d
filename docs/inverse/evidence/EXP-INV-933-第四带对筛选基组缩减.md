---
title: EXP-INV-933 第四带对筛选基组缩减
summary: 49 波和 81 波筛选更快，但在两套第四带对任务上均未保留 113 波的达标数与有效数。
page_type: evidence
status: draft
audience: 光子晶体逆向设计研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-28
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-933
evidence_level: solver_replay
evidence_date: 2026-12-28
evidence_scope: 固定 932 第四带对，仅改变生成后筛选的平面波截断
dataset_scope: 两种引导各 15 批第四带对候选
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261228/EXP-INV-933_202612280445
---

# 能否用更小的基组替代 113 波筛选

**保留 113 波用于第四带对候选复核前的排序。** 49 波与 81 波都减少了筛选用时，但两面板各少达标 2 批与 1 批。算上物理复核，113 波每个有效解的核秒最低。[设计](../../../experiments/research/EXP-INV-933-第四带对筛选基组缩减.md) · [汇总](../../../runs/20261228/EXP-INV-933_202612280445/results.json) · [逐批结果](../../../runs/20261228/EXP-INV-933_202612280445/history.csv)

|物理生成组|筛选基组|达标批次|固定配额有效数|固定配额批内类别之和|筛选总核秒|达标即停核秒 / 解|
|---|---|---:|---:|---:|---:|---:|
|新|49|4/6|103|62|7.60|43.28|
|新|81|5/6|106|60|19.03|41.47|
|新|113|6/6|110|61|36.92|38.10|
|旧|49|7/9|169|90|11.39|15.80|
|旧|81|8/9|178|95|27.62|14.24|
|旧|113|9/9|182|97|54.45|13.50|

沿用 [932](EXP-INV-932-第四带对高阶筛选.md) 的 16 个有效解及 8 类达标条件、每轮 8 个和 32 次上限。计时含原 29 波筛选和追加基组的单线程 CPU 开销。固定配额下，新目标 49 波的类别总数比 113 波多 1，类别覆盖没有随基组大小单调提高。组合判据仍未通过。各基组只有一次筛选计时，未估计设备波动。

新增的 score_binary_margins 接口按分片计算候选的硬带边裕量。WSL Ubuntu meep_env 在每批核对 29 波与 113 波样例，21 项引导和交付测试通过。复用原始候选与 MPB 结果，没有新增求解或生成训练。下一项检验应锁定第四带对的筛选基组，在不同查询上验证收益。
