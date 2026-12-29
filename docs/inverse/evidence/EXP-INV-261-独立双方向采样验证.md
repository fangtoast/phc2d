---
title: EXP-INV-261 独立双方向采样验证
summary: 双方向平均裕量和带宽高估最低，超限数比单轴多四个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-261
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 独立双方向采样验证
dataset_scope: 242 冻结的 16 个预留母系，243 全区 MPB 结果
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-261_202612192230
---

# 独立双方向采样验证

双方向相对轴向的结构平均裕量高估由 0.000182 降至 0.000165，带宽高估由 0.000208 降至 0.000191。母系等权也分别从 0.000166 降至 0.000154、从 0.000190 降至 0.000178。两者均未出现虚假覆盖。

双方向下带边超限 26 个，上带边 3 个，总计 26 个，虚假开隙 3 个。相对均匀修正 14 个且无新增，相对轴向则在三个母系新增 4 个，未修正轴向超限。若关注超限数，优先保留轴向对照。两种策略都只用已有谱回放，实际时间收益待测。

[方案](../../../experiments/research/EXP-INV-261-独立双方向采样验证.md) · [统计](../../../runs/20261219/EXP-INV-261_202612192230/comparison.json) · [逐例](../../../runs/20261219/EXP-INV-261_202612192230/cases.csv) · [核验](../../../runs/20261219/EXP-INV-261_202612192230/verification.log)
