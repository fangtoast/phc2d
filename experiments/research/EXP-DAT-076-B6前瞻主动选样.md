---
title: EXP-DAT-076 B6 前瞻主动选样
summary: 在新母体候选上比较已有 B6 模型与随机选样的 MPB 结果。
page_type: plan
status: draft
audience: 主动学习与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-067, EXP-DAT-075]
---

# EXP-DAT-076 B6 前瞻主动选样

使用256个独立随机场母体生成 B6 / 0.67 的 PWE 引导候选；母体和后代分别对已有冻结评估及开发参考进行1%像素周期近重复筛查，使用新种子并记录完整谱系。[配置](../../configs/research/exp_dat_076_b6_prospective_acquisition.yaml)

从 EXP-DAT-075 三个种子的最后一轮各固定一个 ConvNeXt 成员组成集成，按开隙概率、模型分歧及随机探索选择64个候选；对同一通过筛查的池以固定种子随机选择64个。两组各64个查询，重叠晶胞只计算一次，选择在新候选物理标签出现前冻结。

对查询并集执行81点全 BZ MPB，比较 B6 粗开隙数、0.67 粗覆盖数和查询计算成本；粗开隙候选再执行密集采样及分辨率复核。模型学习目标为 B6 开隙，并非0.67条件分类器，目标覆盖是附加观察。记录求解失败和所有查询，不能只对模型组正例计算分母；单次新母体池不能证明所有分布或连续频率的泛化。
