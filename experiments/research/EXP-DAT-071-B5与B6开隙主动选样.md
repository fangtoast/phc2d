---
title: EXP-DAT-071 B5 与 B6 开隙主动选样
summary: 以已计算的稀缺带对候选开展多轮开隙选样回放。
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
related_results: [EXP-DAT-062, EXP-DAT-067]
---

# EXP-DAT-071 B5 与 B6 开隙主动选样

对 EXP-DAT-067 的已求解开发候选，分别按 B5、B6 构造512个不同母系的候选池，预先固定128个初始训练、64个开发验证和320个候选。相同划分和三组种子下，比较模型选样与随机选样，每轮各查询64个、共三轮；每轮把获得的标签加入下一轮训练。[配置](../../configs/research/exp_dat_071_rare_band_gap_acquisition.yaml)

分类标签为81点粗采样下“该带对是否开隙”，报告逐轮新增粗开隙、同预算随机对照及独立开发母系上的检出和误报。该实验是既有标签的回放，不代表新的前瞻物理查询，也不证明模型学会目标频率；若结果支持，再固定模型在新的母体上前瞻检验并密集复核。
