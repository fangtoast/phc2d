---
title: EXP-DAT-186 B9二值投影配对对照
summary: 在同一批母结构上比较软投影与直通估计对B9开隙的影响。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-23
related_results: [EXP-DAT-176, EXP-DAT-184]
---

<!--
  Paired B9 soft and straight-through projection comparison.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-186 B9二值投影配对对照

EXP-DAT-184 中439 / 512个 B9 候选与各自母结构在1%阈值内相似，0.82的粗覆盖较少。本实验用新种子冻结独立开发母结构，每个目标0.82、0.95各128个；对每个母结构以相同目标、步数及超参数分别生成软投影和二值直通估计两个候选。后者梯度是近似量，不能视为物理求解器的真实梯度。[已有粗筛](../../docs/results/data-provenance/EXP-DAT-184-B9冻结评估粗筛.md) · [配置](../../configs/research/exp_dat_186_b9_paired_projection.yaml)

物理计算前隔离与历史冻结评估数据及其他母谱系的1%周期对称近重复；同一母体的两个候选属于同一谱系，允许彼此接近并报告精确重复。对各方案所有可用候选执行81点十带 MPB，并对各目标粗覆盖对象密集复核。按同母体配对报告二值变化率、开隙、粗覆盖、可靠目标覆盖、可用对数和计算成本；保留失败，不能因方法相关候选被隔离而静默丢弃。

这只研究开发候选生成，不能替代独立测试或生成器筛选前命中率。运行证据保存在 `runs/20261123/EXP-DAT-186_202611231200/`。
