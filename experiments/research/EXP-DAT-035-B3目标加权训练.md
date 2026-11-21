---
title: EXP-DAT-035 B3目标加权训练
summary: 针对留出母系预测闭隙的失败，比较目标正例和带边加权训练。
page_type: plan
status: draft
audience: 数据与逆向设计研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 3 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-034]
---

# EXP-DAT-035 B3目标加权训练

EXP-DAT-034的留出母系有19个0.46粗筛正例，九组预测器却全部预测闭隙。本实验复用相同硬掩膜池、划分、三个模型种子、三种选样策略和每组192次查询；将训练中目标带边误差乘4，对已揭示的0.46目标正例进一步乘10，再按总权重归一化。采集决策只使用当前预测与已揭示标签，未查询候选的标签不参与训练或排序。[配置](../../configs/research/exp_dat_035_b3_weighted_active.yaml)

与未加权基线比较已复核目标命中、留出母系的带边误差和正例检出，并保留误报。权重是在查看该开发母系失败后提出的，该母系不再是独立确认集；若改进，仍须在预留的其他母系和新拓扑上验证，也不能据此推断生成器命中率。
