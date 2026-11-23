---
title: EXP-DAT-012 已有标签主动选样回放
summary: 用冻结的F50频谱比较随机、分歧和目标导向选样。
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
related_results: []
---

# EXP-DAT-012 已有标签主动选样回放

F50源训练划分中随机冻结256个初始样本和2048个隐藏候选，从原验证划分冻结512个验证样本。先排除周期平移与正方对称等价的64×64阈值掩膜。记录源行、分组、频谱采样及数据哈希。F50频谱对应原生几何，输入为阈值硬掩膜，结果用于离线选样诊断；针对实际硬掩膜的MPB复核另行执行。

三个策略使用同一初始集合和候选，独立揭示选中频谱并更新各自模型。九对上下带边由三个不同初始化的卷积网络预测，输入采用2×平均池化的32×32硬掩膜，卷积使用周期padding。每轮选64个，执行三轮。随机组随机选样，分歧组按模型目标裕量标准差选样，目标组按预测裕量、模型分歧及随机探索分别选32、16、16个。目标为 B3–B4 0.46、0.49 和 B4–B5 0.57。每轮固定未揭示数据，输出选中源行、81点目标命中和验证集各带边MAE。

本试点每个策略一个选样随机种子，三个模型种子用于集合预测。完整结论需增加选样随机种子、独立几何来源、硬掩膜真实MPB验证与等核时在线比较。配置为[exp_dat_012_offline_active.yaml](../../configs/research/exp_dat_012_offline_active.yaml)，原始输出存于 `runs/{yyyymmdd}/EXP-DAT-012_时间戳/`。
