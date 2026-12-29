---
title: EXP-INV-210 冻结场双档对照
summary: 全更新双档达标 18 组，冻结场 16 组，平均误差未改善。同点复算发现系统偏差。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-210
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 冻结场双档对照
dataset_scope: 209 的 18 组开发母系，72 次推荐，65 个不同掩膜
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-210_202612191744
---

# 冻结场双档对照

**逐步更新场能没有通过中心误差改善判据。** 全部方案在候选点双档 MPB 均开隙并覆盖目标。达标要求两档中心误差均不超过 0.001 且带边漂移不超过 0.0005。65 个不同掩膜中复用 208 的 18 个，其余 47 个新增计算。

| 更新场能的环节 | 双档达标 /18 | 误差再加最大带边漂移后达标 | 192 档平均中心绝对误差 |
|---|---:|---:|---:|
| 无 | 16 | 16 | 0.000502 |
| 步长 | 17 | 16 | 0.000552 |
| 选址 | 16 | 15 | 0.000585 |
| 两者 | 18 | 15 | 0.000579 |

冻结场在 89 号仅 160 档失准，在 93 号仅 192 档失准。全更新在 192 档仅 5 组误差更低。冻结减全更新的分层配对均值差为 −0.000077，95% 区间 [−0.000154, 0.000001]，160 档也跨零。97 号全更新的绝对带隙宽度为 0.05219，冻结场为 0.03954，后者中心更准。宽度与调频精度应分开判断。

事后固定 Γ、X、Y、M 比较，65 个掩膜的 MPB 192 上下带边均低于 FEM 128，中心平均低 0.000527。改用加密搜索得到的候选点后，MPB 中心变化小于 0.00000003。此批偏差在相同波矢就存在。下一轮先检验网格收敛与跨结构校准，保留未校准与冻结场对照。该批已揭盲，仍缺独立全区 MPB 验证。

[方案](../../../experiments/research/EXP-INV-210-冻结场双档对照.md) · [逐例](../../../runs/20261219/EXP-INV-210_202612191744/cases.csv) · [统计](../../../runs/20261219/EXP-INV-210_202612191744/metrics.json) · [核验](../../../runs/20261219/EXP-INV-210_202612191744/verification.log) · [同点诊断](../../../runs/20261219/EXP-INV-210_202612191744/offset.log)
