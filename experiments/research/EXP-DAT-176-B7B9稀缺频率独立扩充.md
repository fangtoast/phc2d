---
title: EXP-DAT-176 B7B9稀缺频率独立扩充
summary: 用独立周期场探索B7的0.59与B9的0.95稀缺目标覆盖。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-073, EXP-DAT-163, EXP-DAT-162, EXP-DAT-175]
---

<!--
  Independent development candidates for sparse B7 and B9 frequency coverage.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-176 B7B9稀缺频率独立扩充

频率修正版开发集的 B7 / 0.59 和 B9 / 0.95 分别只有4个和7个可靠覆盖晶胞。本实验独立生成512个开发母体，256个以 B7 / 0.59、256个以 B9 / 0.95 为目标，用固定 PWE 参数生成硬二值候选；这是试探，不将 PWE 预测视为物理标签。[当前频率表](../../data/generated/gap_balanced_9000_v43_frequency/frequency_coverage.csv) · [配置](../../configs/research/exp_dat_176_b7_b9_frequency_expansion.yaml)

母体和候选在 MPB 前冻结，并检查与已有数据及 EXP-DAT-175 在途验证、测试母体和候选的1%周期对称近重复。筛选后做81点十带 MPB，所有各自目标粗覆盖候选执行密集波矢与分辨率复核；按目标分别记录候选、粗覆盖、稳定开隙、可靠覆盖与计算成本。若无可靠命中则保留该不利结果，不视为目标物理不可行。[此前库存复核](../../docs/results/data-provenance/EXP-DAT-073-库存近重复筛查.md)

本批用于开发数据扩充，不参与验证或测试划分，也不是生成器筛选前命中率。证据保存在 `runs/20261123/EXP-DAT-176_202611230440/`。

512个候选完成粗筛及目标粗覆盖者密集复核，B7 / 0.59、B9 / 0.95 分别有24、1个可靠覆盖。[复核结果](../../docs/results/data-provenance/EXP-DAT-176-B7B9稀缺频率粗筛.md)
