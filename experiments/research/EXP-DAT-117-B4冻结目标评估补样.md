---
title: EXP-DAT-117 B4 冻结目标评估补样
summary: 为 B4–B5 / 0.57 补充独立冻结的验证与测试结构。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-112, EXP-DAT-113]
---

# EXP-DAT-117 B4 冻结目标评估补样

当前评估候选库中 B4–B5 / 0.57 验证侧无可靠覆盖，测试侧仅2个。本实验事先生成验证与测试各512个独立周期场母体，固定划分和0.57目标；使用既定 PWE 求解设置生成 B4 后代。母体及后代分别与当前开发、所有冻结评估母体与后代及并行开发候选做1%像素周期对齐近重复检查，仅允许后代与自身母体接近。后续开发候选必须排除本批全部母体和后代。[配置](../../configs/research/exp_dat_117_b4_frozen_guidance.yaml)

通过筛查的后代统一执行81点十带 MPB；每个划分按预先冻结顺序最多取100个粗覆盖0.57的候选做密集波矢与分辨率复核。保留失败和缺额，不用测试结构训练模型、调整参数或事后改选。固定引导和粗覆盖筛选影响样本分布，结果服务于评估数据建设，不是生成器筛选前命中率。[复核结果](../../docs/results/data-provenance/EXP-DAT-117-B4冻结目标评估复核.md)
