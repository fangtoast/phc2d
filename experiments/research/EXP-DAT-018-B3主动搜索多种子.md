---
title: EXP-DAT-018 B3主动搜索多种子
summary: 固定候选池和预测器，重复两次主动与随机选样并复用既有物理求解。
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
related_results: [EXP-DAT-015]
---

# EXP-DAT-018 B3主动搜索多种子

沿用EXP-DAT-015的512个候选与三个冻结预测器，选样种子从20261124增加至20261125和20261126。每个种子的目标组和随机组各查询64个。已计算的125个候选直接复用，新增114个唯一候选按r64、9×9全BZ、十条TE能带求解。先冻结两次选样，再读取已有结果和本批结果。每个种子分别报告各目标粗标命中与独立母体数。

三个种子共享候选池与预测器，目标组中预测排序部分相同。结果衡量这个固定池内随机选样差异和查询重复开销，独立母结构与重新训练的多种子试验仍须另行验证。配置见[exp_dat_018_multiseed.yaml](../../configs/research/exp_dat_018_multiseed.yaml)。
