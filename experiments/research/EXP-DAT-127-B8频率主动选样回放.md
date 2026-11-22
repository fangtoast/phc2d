---
title: EXP-DAT-127 B8频率主动选样回放
summary: 使用已有全带边标签检验B8条件选样与随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-118, EXP-DAT-120, EXP-DAT-121]
---

# EXP-DAT-127 B8频率主动选样回放

复用 EXP-DAT-089 与 EXP-DAT-120 已有81点全带边标签，以记录母系分离初始训练、查询池和验证；对 B8–B9 / 0.80、0.84 在相同预算下比较目标选样与随机选样。固定三个训练种子、每轮64次查询和三轮，报告逐轮、累计交叉目标覆盖及带边误差。[配置](../../configs/research/exp_dat_127_b8_frequency_replay.yaml) · [高阶样本结果](../../docs/results/data-provenance/EXP-DAT-120-B8与B9多频粗筛.md)

该池的粗目标命中稀少，回放不消耗新的 MPB 查询，不证明实际节省计算或独立新候选优势。三个种子下两项目标均优于同预算随机选样；需冻结模型后开展前瞻对照及密集复核。[结果与边界](../../docs/results/data-provenance/EXP-DAT-127-B8频率主动选样回放.md) · [逐轮证据](../../runs/20261122/EXP-DAT-127_202611220830/comparison.json)
