---
title: EXP-INV-159 相位与贯通性
summary: 相位与贯通秩联合模型在四组均改善带宽预测，0.49 的单独相位效应未过门槛。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-159
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 既有 MPB 带边的开发统计，未新增求解
dataset_scope: 034 与 v51 开发数据中 B3–B4 已开隙的 1179 例
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-159_202612190127
---

# 相位与贯通性

0.49 组中，单加相位项只在五次划分中的四次改善带宽预测，未通过预设判据。联合加入相位和贯通秩后，四组的五次划分均优于幅值对照。该探索结果支持继续验证两类特征能否互补。

| 已开隙组 | 幅值对照 MAE | 加相位 | 加贯通秩 | 两者都加 | 联合相对 157 降幅 |
|---|---:|---:|---:|---:|---:|
| 0.49 | 0.009055 | 2.26% | 2.08% | 12.48% | 15.10% |
| 0.44 | 0.008925 | 10.57% | −0.06% | 13.08% | 11.46% |
| 自由 | 0.009997 | 3.67% | 7.70% | 25.45% | 26.74% |
| v51 | 0.009656 | 8.63% | 2.46% | 16.27% | 19.85% |

中间三列是五次分组五折平均 MAE 相对幅值对照的降幅。幅值对照在[157](EXP-INV-157-近重复与开隙.md)基础上加入两项三频幅值乘积。相位项用复乘积实部，同时包含幅值权重。各组分别拟合，沿用既有 MPB 标签。

500 次拟合中 54 次秩不足，均含贯通秩。0.44 组介质与空气贯通秩之和恒为 2，两个系数无法分别解释。下一步用秩差替代两个秩，核对少数拓扑样本的影响，并检验跨来源迁移和相位打乱对照。联合模型为加性回归，尚不能据此推断物理耦合或干预方向。

[实验设计](../../../experiments/research/EXP-INV-159-相位与贯通性.md) · [折外指标](../../../runs/20261219/EXP-INV-159_202612190127/metrics.json) · [系数与秩](../../../runs/20261219/EXP-INV-159_202612190127/results.json) · [逐例预测](../../../runs/20261219/EXP-INV-159_202612190127/history.csv) · [复核](../../../runs/20261219/EXP-INV-159_202612190127/verification.log)
