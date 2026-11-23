---
title: EXP-DAT-020 主动选样预测器多种子
summary: 在固定的稀有条件开发池中重复训练预测器并比较三种选样。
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
related_results: [EXP-DAT-013]
---

# EXP-DAT-020 主动选样预测器多种子

沿用EXP-DAT-013的标签富集池、初始集合和物理目标，分别使用20261221及20270121作为模型初始化、训练数据顺序和选样随机种子。每个种子对随机、模型分歧和目标导向三组分别训练三个周期ConvNeXt预测器，每组三轮各揭示64条隐藏频谱。

两组新种子分别保存每轮权重、候选预测、已揭示源行和验证带边误差。与已有20261121结果按每目标、每组和种子汇总，候选池完全相同，物理标签对应原生几何。稀有正例按标签富集、验证样本属于已查阅数据的开发对照；独立母体上的在线物理收益仍单列。配置见[exp_dat_020_active_predictor_seeds.yaml](../../configs/research/exp_dat_020_active_predictor_seeds.yaml)。
