---
title: EXP-INV-455 新起点对角预警全区复核
summary: 全区复核支持对角反超预警和五点纠错，三种设计各确认 38 组保守开隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-455
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 新起点对角预警全区复核
dataset_scope: 448 中 78 个原样及三种终点，去重后 166 个掩膜，B3–B4 TE 全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-455_202612201410
---

# 新起点对角预警全区复核

78 组全部通过数值检查。初始第三带四点峰比指定对角点高不超过 0.003 且差值为正时，8 组有 4 组在交换后被该对角点反超。差值更大时为 1/50，单侧 Fisher 检验 p = 0.000776。另 20 组起初差值非正。反超预警在全区求解数据上复现。

在原法终点，以五点 FEM 估计全区 MPB 宽度。用选定对角点代替轴向点，平均绝对误差由 0.002625 降至 0.001740，降幅 95% 配对区间为 [0.000459, 0.001374]。假正宽由 15 个降到 9 个。[469](EXP-INV-469-对角漏判归因与响应选点.md) 分解剩余误判。

原样无正宽。原法、轴向法、对角法均为 39 个正宽，38 个超过保守门槛。对角法相对原法和轴向法的平均宽度增量分别为 0.000046 和 0.000051，97.5% 区间下端均正。正宽数未增加，设计联合判据未通过。

[逐例带边](../../../runs/20261220/EXP-INV-455_202612201410/design.csv) · [分片](../../../runs/20261220/EXP-INV-455_202612201410/shard_ledger.csv) · [核验](../../../runs/20261220/EXP-INV-455_202612201410/design.sha256)

[方案](../../../experiments/research/EXP-INV-455-新起点对角预警全区复核.md) · [统计](../../../runs/20261220/EXP-INV-455_202612201410/metrics.json)
