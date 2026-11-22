---
title: EXP-DAT-177 B7B9条件选样前瞻对照
summary: 在新独立候选上冻结模型与随机选样，比较B7和B9稀缺频率的物理命中。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-169, EXP-DAT-171, EXP-DAT-176]
---

<!--
  Prospective fixed-model acquisition comparison on sparse band targets.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-177 B7B9条件选样前瞻对照

在 EXP-DAT-176 两个独立目标候选子池上，分别冻结 EXP-DAT-169 的三个种子模型和同预算随机选样，每组查询64个。所有选样结果、模型与候选哈希均在本批 MPB 结果产生前冻结。模型监督包含九个带对，但此前重点加权 B3，B7和B9表现需要独立验证。[候选方案](EXP-DAT-176-B7B9稀缺频率独立扩充.md) · [模型来源](EXP-DAT-169-B3增量回灌对照.md) · [配置](../../configs/research/exp_dat_177_b7_b9_prospective_acquisition.yaml)

复用 EXP-DAT-176 对全部候选的81点十带 MPB，按固定64次预算比较目标粗覆盖与稳定正带隙；目标粗覆盖者经同一密集协议复核后，再比较可靠覆盖的已知命中。若粗阴性未密集复核，可靠命中数是已知下限。种子共用同一候选子池，不能作为独立候选池重复实验；对照衡量候选选样而非生成器筛选前命中率。

证据保存在 `runs/20261123/EXP-DAT-177_202611230500/`。

同预算密集复核中，B7模型三个种子已确认可靠命中10、14、11个，随机组3个；B9各模型包含同一个可靠结构，随机组0个。粗阴性未全部密集复核。[对照结果](../../docs/results/data-provenance/EXP-DAT-177-B7B9选样粗筛.md)
