---
title: EXP-DAT-092 B6 带边预测器对照
summary: 对比带边预测架构和目标加权对频率条件主动选样的影响。
page_type: plan
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-089, EXP-DAT-090, EXP-DAT-092]
---

# EXP-DAT-092 B6 带边预测器对照

EXP-DAT-090 的新候选池中，原带边模型误差较大且频率选样未超过随机。本实验沿用 EXP-DAT-089 已冻结的开发数据、母系划分、两个频率、三个种子和三轮各64次查询，比较 ConvNeXt 无权重、B6 带边加权4倍、以及再对目标覆盖样本加权5倍三种训练方式；基线是原 lifted CNN 和随机选样。[配置](../../configs/research/exp_dat_092_b6_edge_predictor_replay.yaml) · [前瞻诊断](../../docs/results/data-provenance/EXP-DAT-090-B6频率前瞻粗筛.md)

各组独立训练并保存预测、检查点、逐轮选样、验证带边误差和两个频率的交叉覆盖，随机基线复用相同候选池和种子。目标样本权重只由当轮已查询标签计算，不使用未查询标签；加权组在两个频率下训练的是不同模型，不能视为同一个连续频率条件生成器。

对比属于已看过 EXP-DAT-089 和090 结果后的开发回放，候选池包含历史选样偏置且正例少；不将回放结果宣传为独立前瞻性能。保留误差、第一轮和三轮结果及计算成本；若出现候选方案，再以新的冻结候选和真实 MPB 做前瞻比较。

三种子逐轮结果见 [B6带边预测器对照](../../docs/results/data-provenance/EXP-DAT-092-B6带边预测器对照.md)。
