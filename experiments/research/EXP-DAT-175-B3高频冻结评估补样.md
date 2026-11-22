---
title: EXP-DAT-175 B3高频冻结评估补样
summary: 为B3的0.57与0.59构建独立冻结验证和测试候选并执行物理复核。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-052, EXP-DAT-162, EXP-DAT-171]
---

<!--
  Frozen evaluation candidates for B3 high-frequency coverage.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-175 B3高频冻结评估补样

混合集 v43 的开发侧已有 B3 / 0.57、0.59 的可靠覆盖晶胞，验证和测试侧尚无这两个频率的合格样本。本实验先冻结独立验证及测试各256个周期场母体，各按预定顺序分配128个至0.57、128个至0.59，再复用 EXP-DAT-052 的固定物理引导参数。候选和划分在 MPB 计算前固定。[数据审计](../../docs/results/data-provenance/EXP-DAT-162-混合集v43审计.md) · [既有冻结协议](EXP-DAT-052-冻结B3目标评估母体.md) · [配置](../../configs/research/exp_dat_175_b3_frozen_high_frequency.yaml)

母体和后代均按1%周期平移及正方晶格对称近重复规则检查；后代只允许与自身母体匹配。筛选后统一做81点十带 MPB 粗筛，每个划分和目标频率按预定顺序最多取12个粗覆盖对象做密集波矢与空间分辨率复核，保留失败与未开隙结果。若候选不足，记录缺口，不复制凑数。

仅开发侧的既有实验用于确定固定策略；本批测试母系不用于训练、选参或调整策略。数据用于补充独立评估条件，不视为生成器命中率。证据保存在 `runs/20261123/EXP-DAT-175_202611230420/`。

512个候选均完成粗筛，25个目标粗覆盖对象完成密集复核；验证侧在0.57、0.59分别有1、1个可靠覆盖，测试侧分别有2、0个。[复核结果](../../docs/results/data-provenance/EXP-DAT-175-B3高频冻结粗筛.md)
