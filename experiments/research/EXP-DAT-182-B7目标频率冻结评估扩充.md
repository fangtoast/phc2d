---
title: EXP-DAT-182 B7目标频率冻结评估扩充
summary: 用独立冻结母体寻找B7的0.59验证和测试结构。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-162, EXP-DAT-179]
---

<!--
  Frozen evaluation expansion for B7 target frequency.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-182 B7目标频率冻结评估扩充

v48 的 B7 / 0.59 验证侧仅1个可靠覆盖、测试侧为0。本实验在物理计算前冻结验证、测试各256个新的独立周期场母体，使用与 EXP-DAT-179 同类 PWE 目标宽度0.015生成候选，寻找可评估连续频率条件的独立结构。[当前结果](../../docs/results/data-provenance/EXP-DAT-162-混合集v48审计.md) · [配置](../../configs/research/exp_dat_182_b7_059_frozen_expansion.yaml)

母体及后代与已有候选、此前冻结母体及后代执行1%周期对称近重复检查，隔离跨谱系匹配。通过检查的候选全部进行81点十带 MPB；验证和测试各按预先冻结顺序最多取32个粗覆盖候选，执行密集波矢与分辨率复核。记录未开隙和覆盖失败；不以复制补足缺额。

新冻结评估结构不用于训练或选参。实际可靠覆盖数以复核为准；粗阴性未全部密集复核。本实验不作为条件生成器命中率证据。运行证据保存在 `runs/20261123/EXP-DAT-182_202611230800/`。

密集复核后，验证和测试侧各确认17个可靠目标覆盖，尚待合并与跨划分检查。[复核结果](../../docs/results/data-provenance/EXP-DAT-182-B7冻结评估粗筛.md)
