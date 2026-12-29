---
title: EXP-INV-157 近重复与开隙
summary: 对角谐波有助于判断是否开隙，在 0.49 已开隙组的带宽预测增益有限。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-157
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 既有 MPB 带边的开发统计，未新增求解
dataset_scope: 034 的 B3–B4 全部候选及 v51 主带对开发集
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261218/EXP-INV-157_202612182357
---

# 近重复与开隙

对角谐波能帮助区分 B3–B4 是否开隙。在目标频率 0.49 的 115 个已开隙晶胞中，加入它后带宽平均绝对误差仅降低 2.2%。这限制了把它直接用作扩隙目标的依据。

| 条件 | 已判定 / 开隙 | 空气占比二次式 AUC | 加对角幅值 AUC | 已开隙宽度 MAE 降幅 |
|---|---:|---:|---:|---:|
| 自由 | 189 / 126 | 0.469 | 0.850 | 8.6% |
| 0.44 | 190 / 138 | 0.335 | 0.831 | 10.2% |
| 0.49 | 186 / 115 | 0.473 | 0.788 | 2.2% |
| v51 开发集 | 800 / 800 | — | — | 6.9% |

开隙指上下带边之差为正，目标频率可在带隙之外。按来源分别拟合，报告五次分组五折的合并折外 AUC 均值，以及平均 MAE 的相对降幅。各次改善方向一致。折间分值可能偏移，改为逐折计算再平均，0.49 组 AUC 从 0.524 升至 0.800。重复划分共享样本，尚无独立验证。

全部 1376 个晶胞经周期平移和 D4 对称配准，像素差不超过 2% 的 43 对均在原组内，其中 8 对不超过 1%。两档阈值均保留 798 组。11 个数值未决样本仅参与查重。下一步核对求解网格，再检验其他谐波能否在对角幅值之外解释带宽。

[实验设计](../../../experiments/research/EXP-INV-157-近重复与开隙.md) · [折外指标](../../../runs/20261218/EXP-INV-157_202612182357/metrics.json) · [距离与计时](../../../runs/20261218/EXP-INV-157_202612182357/results.json) · [复核](../../../runs/20261218/EXP-INV-157_202612182357/verification.log)
