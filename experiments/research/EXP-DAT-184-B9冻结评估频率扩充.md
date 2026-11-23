---
title: EXP-DAT-184 B9冻结评估频率扩充
summary: 用独立冻结母体补充B9的0.82频率评估样本。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-162, EXP-DAT-183]
---

<!--
  Frozen evaluation expansion for B9 target frequency.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-184 B9冻结评估频率扩充

v49 在 B9 / 0.82 开发集有62个、验证集有3个主带对不同谱系；依开发和验证支持选择0.82，补充独立评估结构。现有数据的测试覆盖已在数据盘点中查看，因此不把目标选择称作对既有测试统计完全盲选；本批新母体在物理计算前冻结，且不用于训练或选参。[数据审计](../../docs/results/data-provenance/EXP-DAT-162-混合集v49审计.md) · [配置](../../configs/research/exp_dat_184_b9_082_frozen_expansion.yaml)

使用新种子生成验证、测试各256个独立周期场母体，按 B9 / 0.82、目标宽度0.015进行 PWE 候选生成。母体及后代与已有数据、EXP-DAT-183 在途开发候选及本批结构执行1%周期对称近重复检查，跨谱系匹配隔离。保留候选统一进行81点十带 MPB；验证和测试各按冻结顺序最多取32个粗目标覆盖候选作密集波矢与分辨率复核，记录未开隙、覆盖失败和筛选数量。

本批只扩充冻结评估数据，不计入生成器筛选前命中率；未选中的粗覆盖和粗阴性不作密集结论。运行证据保存在 `runs/20261123/EXP-DAT-184_202611231000/`。

密集复核后，验证和测试侧均未确认可靠目标覆盖。[复核结果](../../docs/results/data-provenance/EXP-DAT-184-B9冻结评估粗筛.md)
