---
title: EXP-INV-483 第四带直角弱响应加密
summary: 第四带第二侧的归一化响应在 55084 加密后仍下降
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-483
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 第四带直角弱响应加密
dataset_scope: 480 中五个弱效应起点的第四带谷
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-483_202612201610
---

# 第四带直角弱响应加密

55084 在 512 网格上，补第一侧使中心格的归一化频降增加 0.08860，补第二侧使其减少 0.00694。后者远超过 384 与 512 两次结果之差绝对值的两倍 0.000041。其余四例两侧均增加。

第二侧的实际频降由 5.951 增到 6.316，一阶预测由 4.124 增到 4.398，均以百万分之一归一化频率计。预测增幅更大，实际值与预测值之比由 1.443 降至 1.436。后续分别检验初始场能否预测两侧响应差及实际宽度差。

[逐例](../../../runs/20261220/EXP-INV-483_202612201610/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-483_202612201610/verified.sha256)

[方案](../../../experiments/research/EXP-INV-483-第四带直角弱响应加密.md) · [统计](../../../runs/20261220/EXP-INV-483_202612201610/metrics.json)
