---
title: EXP-DAT-149 B3带边预测适配
summary: 比较B3领域数据和目标带对权重对带边预测的影响。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-127, EXP-DAT-142, EXP-DAT-146]
---

# EXP-DAT-149 B3带边预测适配

EXP-DAT-146 中既有模型低估 B3 上带边，目标选样未超过随机组。本实验比较复用原数据、加入 B3 多频粗标签、加入同样标签并提高 B3 带边损失权重三种训练，检查误差能否降低。[失效诊断](../../docs/results/data-provenance/EXP-DAT-146-B3前瞻选样粗筛.md) · [配置](../../configs/research/exp_dat_149_b3_edge_adaptation.yaml)

复用 EXP-DAT-127 的开发训练与验证划分；EXP-DAT-142 的512个独立开发候选以固定种子按母系拆为410个补充训练、102个留出验证，原数据基线不读取补充训练标签，三组均在相同留出样本评价。固定三个训练种子、每种子三成员 ConvNeXt、15轮训练，使用同一九带边模型架构；权重组对 B3 带边损失加权4倍。记录上下边误差、偏差、带边次序错误及0.57、0.59频率条件下的粗覆盖排序情况。

EXP-DAT-146 的155个已查询开发候选不参与训练或调参，作为额外跨池诊断，核验结构与母系隔离；但本实验在观察其失效之后提出，该批不能作为最终独立确认。训练与评估均使用81点数值标签；若本次诊断改善，仍需在新母体池预先冻结模型、与随机选样按同预算前瞻比较，并进行密集 MPB 复核。证据保存于 `runs/20261122/EXP-DAT-149_202611221210/`。

加入数据及加权降低上带边误差，但全部102个留出结构仍被预测为带边倒置；误差下降尚未证明选样效率改善。[结果](../../docs/results/data-provenance/EXP-DAT-149-B3带边预测适配.md)
