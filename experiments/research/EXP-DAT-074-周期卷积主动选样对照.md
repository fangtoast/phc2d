---
title: EXP-DAT-074 周期卷积主动选样对照
summary: 在相同离线回放数据与预算下比较周期卷积和现有主动选样模型。
page_type: plan
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-071]
---

# EXP-DAT-074 周期卷积主动选样对照

沿用 EXP-DAT-071 的 B5、B6 已冻结母体系划分、81点开隙标签、三个种子、三轮各64个查询及模型选样规则；替换为使用周期填充的 lifted CNN，比较相同种子的随机选样和 ConvNeXt 模型选样。[配置](../../configs/research/exp_dat_074_rare_band_periodic_classifier.yaml) · [原回放结果](../../docs/results/data-provenance/EXP-DAT-071-B5与B6主动选样回放.md)

记录每轮粗开隙数和独立开发验证母体上的排序与阈值检出。共同验证集样本较少，结果属于架构探索，优势需通过新的前瞻 MPB 查询以及不同母体数据验证；本实验不评价目标频率生成能力。
