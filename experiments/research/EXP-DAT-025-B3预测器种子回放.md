---
title: EXP-DAT-025 B3预测器种子回放
summary: 在已完成物理筛选的开发候选池中比较额外预测器种子的选样。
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
related_results: [EXP-DAT-015, EXP-DAT-020, EXP-DAT-022]
---

# EXP-DAT-025 B3预测器种子回放

用EXP-DAT-020的两个额外训练种子分别对EXP-DAT-015的512个候选评分，沿用每组64次查询、相同目标和母系上限的随机与目标选样规则。候选物理标签来自EXP-DAT-015、018、022对同一池的完整81点求解；粗筛正例的密采样结果完成后再汇总可靠命中。按每个预测器种子记录选中的候选、预测器权重哈希、命中数和母系数。

这是共享候选池和开发数据的回放，随机组、候选和部分母体相互重叠；它衡量模型初始化变化对该池选样的影响，不代替独立候选池或新母体上的在线对照。[配置](../../configs/research/exp_dat_025_online_predictor_replay.yaml)
