---
title: EXP-INV-349 分歧后交换调频策略
summary: 首次分歧用仅能量、后续用三圈命中 27/64，两种模型各自连续使用均为 25/64，未确认稳定收益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-349
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 分歧后交换调频策略
dataset_scope: 346 后 32 个起点双目标，240 步四点 FEM 交叉续算
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-349_202612200528
---

# 分歧后交换调频策略

在 [348](EXP-INV-348-六步选址首次分歧.md) 的原路径上，从首次分歧的下一轮起交换模型，保持每个请求六次候选求解。仅能量先选、三圈接手的命中数最高，差异集中在少数起点。首次分歧和后续策略对终点裕量的平均贡献区间均跨零。

| 首次分歧 | 后续 | 四点开隙 | 覆盖目标 |
|---|---|---:|---:|
| 三圈 | 三圈 | 45 | 25 |
| 三圈 | 仅能量 | 42 | 24 |
| 仅能量 | 三圈 | 43 | 27 |
| 仅能量 | 仅能量 | 43 | 25 |

四种组合只有五个请求的命中判断不完全相同。起点 0、12 在仅能量先选时成功，29 在三圈先选时成功，28 需要三圈接手，16 仅在仅能量先选且三圈接手时成功。后两例均为目标 0.44。[350](EXP-INV-350-调频反超与带边竞争.md) 已发现的 14 个反超请求在四种组合中命中状态均不变。

将仅能量换成三圈，固定后续策略并对两种后续等权平均，首次选择对终点裕量的平均贡献为 −0.000799，按起点配对的 95% 区间为 [−0.001999, 0.000345]。固定首次选择后，后续贡献为 0.000206，区间 [−0.000162, 0.000616]。两者相加复现原差值 −0.000594。命中率贡献分别为 −2.34 和 +2.34 个百分点，区间均包含零。

[351](EXP-INV-351-分叉后的候选位置覆盖.md) 表明分叉会改变后续候选池。下一步检验共享像素随机顺序下的搜索结果，并复核起点 16 和 28 的全区带边。此处为四点探索结果。

[方案](../../../experiments/research/EXP-INV-349-分歧后交换调频策略.md) · [贡献分解](../../../runs/20261220/EXP-INV-349_202612200528/metrics.json) · [终点](../../../runs/20261220/EXP-INV-349_202612200528/endpoints.csv) · [开隙诊断](../../../runs/20261220/EXP-INV-349_202612200528/gap_check.csv) · [核验](../../../runs/20261220/EXP-INV-349_202612200528/gap_verified.sha256)
