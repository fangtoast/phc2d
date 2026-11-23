---
title: EXP-DAT-193 B9同条件候选复核
summary: 七个事后选出的B9候选中六个保留稳定带隙，两侧各一个覆盖目标频率。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-193
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 七个同提案频率粗覆盖候选的密集复核
dataset_scope: EXP-DAT-192冻结验证与测试候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-193_202611231900
---

<!--
  Retrospective B9 same-condition candidate replay.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-193 B9同条件候选复核

从 EXP-DAT-192 的冻结候选中事后选出7个同提案频率粗覆盖结构，全部密集复核后，**6个保留稳定带隙**；验证侧0.82与测试侧0.95各有1个结构可靠覆盖目标。[密集复核](../../../runs/20261123/EXP-DAT-193_202611231900/dense_comparison.json)

| 划分与目标 | 粗覆盖并复核 | 稳定开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|
| 验证 / 0.82 | 3 | 3 | 1 |
| 测试 / 0.95 | 4 | 3 | 1 |

两个目标覆盖晶胞在 WSL `meep_env` 的 r128 下复算已定位带边波矢，均与 M9 一致；这是固定点交叉检查，不是全布里渊区重算。它们保持原验证、测试划分，尚未计入 v50，也不回灌开发训练。[验证点](../../../runs/20261123/EXP-DAT-193_202611231900/wsl_validation_fixed_edges/results.json) · [测试点](../../../runs/20261123/EXP-DAT-193_202611231900/wsl_test_fixed_edges/results.json)

选择发生在粗频谱已知之后，结果属于探索性补样，不能解释为独立前瞻命中率或最终隐藏测试。[实验方案](../../../experiments/research/EXP-DAT-193-B9同条件冻结候选复核.md) · [原冻结候选](EXP-DAT-192-B9跨目标冻结评估复核.md)
