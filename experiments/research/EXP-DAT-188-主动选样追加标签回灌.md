---
title: EXP-DAT-188 主动选样追加标签回灌
summary: 用两批新开发候选的完整粗标签检验增量回灌的模型影响。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-178, EXP-DAT-179, EXP-DAT-183, EXP-DAT-185]
---

<!--
  Incremental multiband active-learning model training.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-188 主动选样追加标签回灌

将 EXP-DAT-179 与183 的全部已计算开发候选81点带边加入 EXP-DAT-178 的扩充训练数据，开隙和未开隙标签均保留；重复掩膜与母系必须排除，原训练及留出划分保持不变。使用相同模型设置和三个匹配种子训练，再与 EXP-DAT-178 扩充版比较同一开发留出集的带边误差、开隙检出和误报。[配置](../../configs/research/exp_dat_188_multiband_incremental.yaml) · [原模型诊断](../../docs/results/data-provenance/EXP-DAT-178-多带对回灌诊断.md)

EXP-DAT-179 与183 一旦用于回灌，就不再是回灌后模型的独立前瞻测试。留出集反复用于开发，只能作为诊断；训练后需重新冻结独立候选和同预算随机选择，再经真实 MPB 与密集复核判断选样是否改善。此实验不改变生成器筛选前命中率的最终指标。[既有选样复验](../../docs/results/data-provenance/EXP-DAT-183-多带对主动选样复验.md)

证据保存在 `runs/20261123/EXP-DAT-188_202611231400/`。

三个种子训练和留出诊断完成；B7与B9的开隙预测变得保守。后续独立前瞻对照中B7新旧模型可靠命中均高于共享随机组，但追加回灌未在所有种子下改善；B9无已确认命中。[诊断结果](../../docs/results/data-provenance/EXP-DAT-188-追加标签回灌诊断.md) · [独立对照](../../docs/results/data-provenance/EXP-DAT-189-追加回灌前瞻粗筛.md)
