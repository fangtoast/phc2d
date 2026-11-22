---
title: EXP-DAT-171 B3回灌多种子独立前瞻
summary: 在独立候选池比较回灌前后模型与随机策略的同预算物理命中。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-159, EXP-DAT-164, EXP-DAT-167, EXP-DAT-169, EXP-DAT-170]
---

# EXP-DAT-171 B3回灌多种子独立前瞻

EXP-DAT-169 的事后诊断不能证明回灌提升选样。本实验先产生512个新开发母体，分别用固定物理引导产生0.57和0.59候选各256个；筛查与历史、冻结评估和在途结构的周期对称近重复后，使用全部通过的共同候选池。[诊断结果](../../docs/results/data-provenance/EXP-DAT-169-B3增量回灌对照.md) · [配置](../../configs/research/exp_dat_171_b3_incremental_prospective.yaml)

冻结 EXP-DAT-159 旧模型与 EXP-DAT-169 回灌模型各三个匹配种子；每个模型分别按0.57、0.59各选64个，共享随机组另选64个。每组名单及模型、候选和选样哈希均在本池 MPB 前冻结；对选择并集做81点十带 MPB，再对任一目标粗覆盖候选做密集波矢和分辨率复核。以每组64次查询为分母报告粗覆盖、可靠覆盖、组间重叠与不利结果。

本实验比较预先生成候选上的主动选样，不是生成器筛选前命中率。仅粗覆盖候选进行密集复核可能遗漏粗阴性；三个种子共用候选池与随机组，不是三个独立候选池。证据保存在 `runs/20261123/EXP-DAT-171_202611230400/`。

13组去重后268个候选完成81点粗算，24个不同目标粗覆盖结构经密集复核，17个保持稳定开隙；粗阴性抽查另行实施。[对照结果](../../docs/results/data-provenance/EXP-DAT-171-B3回灌多种子前瞻粗筛.md)
