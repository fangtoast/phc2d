---
title: EXP-DAT-189 追加回灌独立前瞻对照
summary: 在新候选池比较追加回灌前后模型与随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-183, EXP-DAT-188]
---

<!--
  Independent prospective active selection following incremental training.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-189 追加回灌独立前瞻对照

针对 B7 / 0.59 与 B9 / 0.95 各生成256个独立开发候选，比较 EXP-DAT-178 扩充模型、EXP-DAT-188 追加回灌模型的三个匹配种子和共享随机组，每组每个目标各选择64个。候选先做已有数据及谱系近重复筛查，在任何目标候选 MPB 标签产生前冻结全部排名与选样。对全部去重候选做81点十带 MPB，对目标粗覆盖候选做密集波矢与分辨率复核。[回灌诊断](../../docs/results/data-provenance/EXP-DAT-188-追加标签回灌诊断.md) · [配置](../../configs/research/exp_dat_189_multiband_active_prospective.yaml)

按目标、种子及方法报告实际查询数、粗覆盖、可靠目标覆盖，保留失败和组间共享候选；未密集复核的粗阴性使可靠命中为确认下限。比较针对候选挑选，不是生成器筛选前命中率。候选不用于本轮模型训练；若后续回灌，须另建独立前瞻池。

运行证据保存在 `runs/20261123/EXP-DAT-189_202611231500/`。

512个候选完成粗筛，50个目标粗覆盖候选均完成密集复核；B7新旧模型可靠命中均高于共享随机组，B9无已确认命中。[对照结果](../../docs/results/data-provenance/EXP-DAT-189-追加回灌前瞻粗筛.md)
