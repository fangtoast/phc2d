---
title: EXP-DAT-178 多带对标签回灌训练
summary: 以匹配种子和一致训练目标比较新增开发标签前后的多带对带边预测。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-169, EXP-DAT-171, EXP-DAT-176, EXP-DAT-177]
---

<!--
  Matched multiband retraining with newly queried development labels.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-178 多带对标签回灌训练

以 EXP-DAT-169 的训练数据为共同起点，分别训练不增加数据和增加 EXP-DAT-171、176 全部已求解开发查询标签的模型；每个数据版本使用相同九带边 ConvNeXt、三个匹配种子与 B3、B7、B9 相同带对权重。正、非正开隙标签均保留，标签为81点 MPB 结果。[配置](../../configs/research/exp_dat_178_multiband_incremental.yaml) · [B3前瞻数据](EXP-DAT-171-B3回灌多种子独立前瞻.md) · [B7B9前瞻数据](EXP-DAT-176-B7B9稀缺频率独立扩充.md)

维持原开发数据划分，核对新增掩膜与母系不进入冻结验证、测试候选；EXP-DAT-175 验证和测试结构不得参与训练。先对原留出集做带边误差及开隙诊断。EXP-DAT-171与176已用于训练，不能再作为此训练后模型的独立前瞻成绩；下一轮须在新候选池和固定同预算随机对照下，用 MPB 检验回灌是否提高可靠目标命中。[当前前瞻基线](EXP-DAT-177-B7B9条件选样前瞻对照.md)

训练结果与生成器筛选前命中率分别记录。证据保存在 `runs/20261123/EXP-DAT-178_202611230520/`。

六组模型训练及原481个开发留出晶胞诊断完成；B3带边误差在三个种子下降，B7检出仍低，B9误报随种子变化。[诊断结果](../../docs/results/data-provenance/EXP-DAT-178-多带对回灌诊断.md)
