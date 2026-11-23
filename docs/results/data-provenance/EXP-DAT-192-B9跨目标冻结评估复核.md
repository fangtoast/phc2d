---
title: EXP-DAT-192 B9跨目标冻结评估复核
summary: B9的0.95验证与0.82测试各获得一个密集复核的可靠覆盖候选。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-192
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 独立冻结候选81点粗筛与目标粗覆盖密集复核
dataset_scope: B9验证与测试各512个独立母体候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-192_202611231800
---

<!--
  Frozen B9 cross-target validation replay.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-192 B9跨目标冻结评估复核

此前 v50 的 B9–B10 在验证侧没有可靠覆盖0.95的主带对结构，测试侧没有可靠覆盖0.82的主带对结构。本批独立冻结候选经过密集 MPB 复核后，**两个缺口各找到1个可靠覆盖候选**；它们尚未分配进入均衡实体。[v50审计](EXP-DAT-191-均衡集v50审计.md) · [密集复核汇总](../../../runs/20261123/EXP-DAT-192_202611231800/dense_comparison.json)

| 划分与目标 | 候选数 | 81点粗覆盖 | 密集复核可靠覆盖 | 可靠带隙区间约 $a/\lambda$ |
|---|---:|---:|---:|---:|
| 验证 / 0.95 | 512 | 1 | 1 | 0.94855–0.96123 |
| 测试 / 0.82 | 512 | 3 | 1 | 0.81875–0.82494 |

验证候选采用0.82、测试候选采用0.95的 PWE 提案条件；这些跨目标设置由历史观察启发。母体、划分和评估目标在本批物理计算前冻结，1,024个候选全部完成粗筛，四个各自目标粗覆盖候选全部密集复核。区间按数值误差收缩，不表示其余粗阴性已完成密集复核；每个目标仅1个可靠候选，不足以评估分布或方法普适性。[冻结方案](../../../experiments/research/EXP-DAT-192-B9跨目标冻结评估补样.md) · [候选近重复](../../../runs/20261123/EXP-DAT-192_202611231800/child_near_summary.json)

两个候选的已定位带边波矢在 WSL `meep_env` 的 r128 固定点复算与 M9 一致。这是固定点交叉检查，不是独立全布里渊区重算。验证和测试候选不回灌开发训练；由于目标与方法依据历史结果选择，它们也不是最终隐藏测试。[验证点](../../../runs/20261123/EXP-DAT-192_202611231800/wsl_validation_fixed_edges/results.json) · [测试点](../../../runs/20261123/EXP-DAT-192_202611231800/wsl_test_fixed_edges/results.json)
