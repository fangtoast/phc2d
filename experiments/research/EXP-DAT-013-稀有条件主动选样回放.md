---
title: EXP-DAT-013 稀有条件主动选样回放
summary: 将已知稀有正例加入冻结开发池，检查主动选样对B3和B4条件的学习。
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
related_results: [EXP-DAT-012]
---

# EXP-DAT-013 稀有条件主动选样回放

EXP-DAT-012的随机隐藏池在 B3–B4 的0.46、0.49均无正例，无法评价该条件下的发现效率。此试点预先用已知标签从 F10 和 F50 按条件补充稀有正例后冻结池：初始集分别有1、1、8例，隐藏池分别有2、1、34例，验证集分别有1、1、6例，对应B3/0.46、B3/0.49、B4/0.57。再运行三种相同预算的独立选样，评估有正例的条件下的发现和验证带边误差。

数据经精确周期平移与方格对称掩膜去重，保存源库、源行及掩膜。由于以标签构建稀有正例富集池，命中率反映冻结池内对照，不能当作自然随机结构池的真实产率。源频谱来自原生几何，仍需硬掩膜MPB复核。

三组共享池与初始样本，各自维护标签状态及三个不同初始化的周期ConvNeXt预测器。三轮各揭示64个，目标组的32/16/16分别用于预测裕量、集合分歧、随机探索。使用30训练epoch，记录每轮权重、全池预测、所选样本和验证误差。正式置信判断需多组选择随机种子以及新母体、同物理成本在线对照。配置为[exp_dat_013_enriched_active.yaml](../../configs/research/exp_dat_013_enriched_active.yaml)。
