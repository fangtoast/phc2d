---
title: EXP-DAT-029 硬掩膜主动选样回放
summary: 在母系隔离的硬掩膜物理标签池上比较重新训练的预测器和选样策略。
page_type: plan
status: draft
audience: 数据与逆向设计研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-015, EXP-DAT-022]
---

# EXP-DAT-029 硬掩膜主动选样回放

使用EXP-DAT-015、018、022对同一512个硬掩膜完成的81点MPB频谱，按母体或独立场种子随机分组为初始训练、隐藏候选和验证组，组间不重叠。冻结划分后比较随机、模型分歧和目标导向选样，各3轮、每轮64次、每组3个预测器，使用3个模型种子。训练及验证均使用同一种硬掩膜物理标签，记录带边误差、选中结构与来源、粗筛目标命中和计算时间。[配置](../../configs/research/exp_dat_029_hard_active_replay.yaml)

本次固定划分的初始、候选、验证结构数为90、347、75；对应母系数为60、182、60。B3 / 0.46 在整个候选池没有粗筛正例，B3 / 0.49 的22个粗筛正例都在候选侧、初始和验证侧均为0。因目标稀疏且已有开发探索，结果只能检验此固定池的选样与全谱带边学习，不能代表0.46的学习能力、独立盲测或生成器表现。
