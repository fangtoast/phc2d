---
title: EXP-DAT-192 B9跨目标冻结评估补样
summary: 使用独立冻结母体探索B9的0.95验证和0.82测试缺口。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-184, EXP-DAT-187, EXP-DAT-191]
---

<!--
  Frozen B9 evaluation candidates using cross-target proposals.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-192 B9跨目标冻结评估补样

v50 的 B9 / 0.95 验证与 B9 / 0.82 测试均无可靠覆盖结构。各自冻结512个全新独立周期场母体，分别用于验证与测试；前者使用0.82的 PWE 条件提出候选、后者使用0.95的 PWE 条件提出候选。这个跨目标设置来自 EXP-DAT-187 各发现一个反向覆盖的事后观察，是否可重复必须由本批独立 MPB 结果判断。[v50频率表](../../runs/20261123/EXP-DAT-191_202611231700/data/generated/gap_balanced_9000_v50_frequency/frequency_coverage.csv) · [跨频观察](../../docs/results/data-provenance/EXP-DAT-187-B9跨频库存复核.md) · [配置](../../configs/research/exp_dat_192_b9_cross_target_frozen.yaml)

生成前固定母体、划分及目标；对母体与后代检查既有结构及跨谱系1%周期对称近重复。保留每个排除原因，过滤后冻结验证、测试候选再进行81点 MPB；分别按评估目标0.95和0.82识别粗覆盖候选，全部做密集波矢与分辨率复核。记录粗覆盖、稳定开隙、可靠目标覆盖、样本谱系和计算成本；零命中照实保留，不证明频率不可实现。

本批仅补充冻结验证和测试候选，不回灌开发训练。已根据历史结果选择目标和方法，因此不作为最终隐藏测试；形成新版本前须复核其与当前全部在途数据的划分关系。

四个目标粗覆盖候选已全部密集复核；验证侧0.95和测试侧0.82各有1个可靠覆盖候选，两个晶胞的带边固定点均经 WSL 交叉检查。这些候选尚未分配进新均衡实体。[复核结果](../../docs/results/data-provenance/EXP-DAT-192-B9跨目标冻结评估复核.md)

运行证据保存在 `runs/20261123/EXP-DAT-192_202611231800/`。
