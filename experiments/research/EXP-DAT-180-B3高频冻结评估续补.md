---
title: EXP-DAT-180 B3高频冻结评估续补
summary: 用独立冻结母体继续寻找B3的0.59验证和测试样本。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-175, EXP-DAT-179]
---

<!--
  Additional frozen evaluation search for B3 high frequency.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-180 B3高频冻结评估续补

EXP-DAT-175 的 B3 / 0.59 冻结验证和测试分别确认1个和0个可靠目标覆盖。本实验使用新种子冻结验证、测试各256个独立母体，全部针对0.59；PWE 目标宽度由先前0.015改为0.03，以探索更大的带边余量。两批母体独立，结果差异不能单独归因于宽度参数。[前批结果](../../docs/results/data-provenance/EXP-DAT-175-B3高频冻结粗筛.md) · [配置](../../configs/research/exp_dat_180_b3_059_frozen_expansion.yaml)

生成前锁定谱系和划分，对母体及后代检查与既有数据、EXP-DAT-179 在途开发候选和本批其他结构的1%周期对称近重复。通过筛查后统一计算81点十带 MPB；验证和测试各按冻结顺序最多取32个粗目标覆盖对象执行密集波矢与分辨率复核。记录全部失败、未开隙和目标不覆盖结果；缺额不以复制补足。

本批只构建新的独立评估候选，不用于模型训练、选参或生成器命中率声明。证据保存在 `runs/20261123/EXP-DAT-180_202611230700/`。

512个候选完成粗筛，验证和测试分别有3、9个粗覆盖0.59；密集复核后分别有0、1个可靠目标覆盖。[粗筛结果](../../docs/results/data-provenance/EXP-DAT-180-B3高频评估续补粗筛.md)
