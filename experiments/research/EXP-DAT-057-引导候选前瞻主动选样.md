---
title: EXP-DAT-057 引导候选前瞻主动选样
summary: 在新引导候选上先冻结分类选样和随机选样，再用MPB比较。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-043, EXP-DAT-054, EXP-DAT-055]
---

# EXP-DAT-057 引导候选前瞻主动选样

对 EXP-DAT-055 中指定0.46的512个开发侧引导后代，在任何本批 MPB 标签出现前冻结两组各64次查询。随机组均匀抽取；目标组一半按分类分数、一季度按三个模型的分歧、一季度随机探索。固定使用 EXP-DAT-054 的三个随机选样训练运行中第二轮第一个分类器，不依据测试组选择模型；其已知留出开发表现较弱。冻结检查点、候选、预测及选样哈希。[配置](../../configs/research/exp_dat_057_guided_prospective_acquisition.yaml)

在 EXP-DAT-055 的统一81点十带二值 MPB 结果回收后，按两组各64次预算比较 B3–B4 / 0.46 粗覆盖数；允许两组选样重叠并记录交集。对双方实际选中的粗覆盖候选执行密集复核，分别统计可靠目标命中。候选后续全部求解以衡量未被选中的结构；不得使用本批未查询标签调整已经冻结的选样。本实验检验一次已指定分类方法的前瞻查询，不是连续频率生成器验收。
