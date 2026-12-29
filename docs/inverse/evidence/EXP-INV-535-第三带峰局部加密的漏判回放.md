---
title: EXP-INV-535 第三带峰局部加密的漏判回放
summary: 两轮加密时重选中心纠正五例中的四例，固定中心纠正三例，59410 的形状分支仍漏判。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-535
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 第三带峰局部加密的漏判回放
dataset_scope: 两个分支共 195 个 MPB 有效终点，192 网格 FEM，最多补 16 个波矢
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-535_202612201920
---

# 第三带峰局部加密的漏判回放

以全区 MPB 128 的宽度符号为对照。固定原峰加密纠正三个终点，第一圈结束后更新中心再加密纠正四个。两种方法均未新增符号错误。原样本中没有一种方法纠正全部五个终点。下表为归一化频率的百万分之一。

| 晶胞 | 方法 | 原宽度 | 第一圈 | 固定中心两圈 | 更新中心两圈 |
|---|---|---:|---:|---:|---:|
| 59410 | 交互 | 449 | 114 | 110 | −82 |
| 78995 | 交互 | 35 | −320 | −320 | −418 |
| 86673 | 交互 | 293 | −90 | −317 | −179 |
| 59410 | 形状 | 2 | 2 | 2 | 2 |
| 86673 | 形状 | 297 | −101 | −357 | −166 |

59410 的形状分支把峰定位在 (−0.5, 0)，MPB 峰却在约 (−0.0303, 0.3333)。局部加密范围无法覆盖这个竞争区域。下一步应在相同测点预算下比较围绕单峰加密与分散检查不同竞争峰的效果。样本已揭盲，开隙符号的变化仍受 532 所列数值误差限制。

[逐例](../../../runs/20261220/EXP-INV-535_202612201920/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-535_202612201920/verified.sha256)

[方案](../../../experiments/research/EXP-INV-535-第三带峰局部加密的漏判回放.md) · [统计](../../../runs/20261220/EXP-INV-535_202612201920/metrics.json)
