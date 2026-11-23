---
title: EXP-DAT-197 B1低频物理引导配对探索
summary: 比较独立周期场原母体和0.23物理引导后代的B1带隙。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-195, EXP-DAT-196, EXP-DAT-197]
---

<!--
  Paired independent-field and PWE-guided B1 low-frequency exploration.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-197 B1低频物理引导配对探索

低频母体的周期偏移粗筛未找到 B1 / 0.23。另冻结256个独立周期场开发母体，以同一个母体为起点，分别保留原图和有限平面波展开（PWE）引导的0.23候选，比较能否提高该频率的 B1–B2 粗覆盖。[偏移粗筛](../../docs/results/data-provenance/EXP-DAT-196-B1低频偏移粗筛.md) · [配置](../../configs/research/exp_dat_197_b1_pwe_paired.yaml)

母体和参数在 MPB 前冻结。对母体、后代与 v51 候选、冻结评估池及 EXP-DAT-196 候选进行1%周期对称近重复检查；仅允许同一配对内接近，跨母系或与参考池接近的配对应隔离。保留配对身份并对完全相同掩膜去重后计算，避免把同一结构多计为独立母体。对原母体与引导后代均执行81点十带 MPB，报告有效配对数、两侧粗开隙、粗目标覆盖、重合和求解开销；全部目标粗覆盖及事先确定的最多16个最接近目标的粗阴性进行密集复核。

PWE 是低精度物理引导，不是已训练的主动学习模型；其分数和粗 MPB 结果不是密集验证结论。结果属于开发探索，不回灌冻结评估集；零命中不能证明0.23不可实现。运行证据保存在 `runs/20261123/EXP-DAT-197_202611232300/`。

256个固定原母体已完成81点基线计算，其中32个粗开隙、0个粗覆盖0.23；筛查后的178对母体和后代粗目标覆盖均为0。最接近目标的16个不同结构已密集复核，1个稳定开隙、0个可靠覆盖0.23。[基线统计](../../runs/20261123/EXP-DAT-197_202611232300/parent_coarse_diagnostic.json) · [配对结果](../../docs/results/data-provenance/EXP-DAT-197-B1物理引导配对粗筛.md)
