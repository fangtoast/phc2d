---
title: EXP-DAT-121 B9物理引导配对诊断
summary: 在相同母体上比较高阶带对的PWE截断与二值前向。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-050, EXP-DAT-100, EXP-DAT-120]
---

# EXP-DAT-121 B9物理引导配对诊断

EXP-DAT-120 中 B9 两个目标频率没有粗覆盖，且多数生成硬掩膜与自身母体完全相同。本实验固定已有的两个开发母体分片，分别比较原截断2软前向基线、截断3软前向和截断3二值前向，检验这些设置是否改变硬晶胞和81点 MPB 结果。[粗筛诊断](../../docs/results/data-provenance/EXP-DAT-120-B8与B9多频粗筛.md) · [配置](../../configs/research/exp_dat_121_b9_guidance_ablation.yaml)

目标0.78和0.88各使用预定32个相同母体；沿用原学习率、优化步数、目标宽度和正则参数，基线复用 EXP-DAT-120 的已计算后代。新后代与已计算掩膜按像素去重并复用已有标签，对新掩膜统一做81点 MPB。逐母体记录不同设置的硬掩膜变化、粗开隙、目标覆盖及配对差异，保留失败与计算成本；如后续用于训练，仍须完成跨来源近重复筛查与密集复核。

直通估计的梯度是近似，改变截断与前向方式不能单独确定先前失败原因；本开发侧配对试验只决定下一步搜索设置，不代表物理可行域、独立评估或生成器命中率。[配对结果](../../docs/results/data-provenance/EXP-DAT-121-B9物理引导配对诊断.md)
