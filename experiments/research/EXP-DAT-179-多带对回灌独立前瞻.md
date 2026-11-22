---
title: EXP-DAT-179 多带对回灌独立前瞻
summary: 在新候选池中比较多带对模型回灌前后与随机策略的同预算物理命中。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-176, EXP-DAT-177, EXP-DAT-178]
---

<!--
  Independent prospective comparison after matched multiband retraining.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-179 多带对回灌独立前瞻

EXP-DAT-178 的回灌前后模型在原留出集上表现随带对及种子变化。本实验用新种子生成独立开发母体512个，按固定 PWE 参数分别生成 B7 / 0.59、B9 / 0.95 各256个候选，并在物理计算前完成与已有数据、在途候选和冻结评估的1%周期对称近重复筛查。[回灌诊断](../../docs/results/data-provenance/EXP-DAT-178-多带对回灌诊断.md) · [先前候选协议](EXP-DAT-176-B7B9稀缺频率独立扩充.md) · [配置](../../configs/research/exp_dat_179_multiband_incremental_prospective.yaml)

每个目标子池分别冻结 EXP-DAT-178 回灌前与回灌后三个匹配种子，以及共享随机组；每组查询64个。冻结完成后统一计算所有候选的81点十带 MPB，对自身目标粗覆盖者执行密集波矢和分辨率复核。报告每组64次查询的目标粗覆盖、已知可靠目标覆盖与组间重叠；未密集复核粗阴性时，可靠命中是下限。此对照比较候选选样而非生成器筛选前命中率，三个种子共用候选子池。

证据保存在 `runs/20261123/EXP-DAT-179_202611230600/`。

新候选池密集复核后，B7 / 0.59 回灌前模型三种子已确认7、6、14 / 64，回灌后16、17、14 / 64，随机7 / 64；B9 / 0.95各组均无已确认可靠命中。粗阴性未全部密集复核。[前瞻对照](../../docs/results/data-provenance/EXP-DAT-179-多带对回灌前瞻粗筛.md)
