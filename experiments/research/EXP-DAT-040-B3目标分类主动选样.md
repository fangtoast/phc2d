---
title: EXP-DAT-040 B3目标分类主动选样
summary: 在固定开发回放池上比较目标覆盖分类选样和随机基线。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-034, EXP-DAT-035]
---

# EXP-DAT-040 B3目标分类主动选样

EXP-DAT-034 与 035 的带边回归均未在留出母系正确检出0.46覆盖。本实验在同一个已完成物理标记的开发池、相同初始集、候选集、验证组和三个随机种子下，改为二分类预测 B3–B4 是否覆盖0.46。与基线相同架构的三成员 ConvNeXt 集成用已揭示标签训练，正例损失权重10；每轮分别按随机、集成分歧和目标预测加探索选64个候选，合计192次查询。未查询标签不能用于训练或选样。[配置](../../configs/research/exp_dat_040_b3_classifier.yaml)

对照 EXP-DAT-034 的随机与带边目标策略，按同一密集复核证据统计可靠命中和记录母系；对单个留出母系报告0.5阈值的检出和假阳性。分类模型针对固定0.46，不具备连续频率条件；该母系已用于开发决策，不能视作独立测试。
