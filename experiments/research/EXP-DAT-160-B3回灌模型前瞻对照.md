---
title: EXP-DAT-160 B3回灌模型前瞻对照
summary: 在新候选池前瞻比较标签回灌模型、原模型与同预算随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-22
related_results: [EXP-DAT-150, EXP-DAT-151, EXP-DAT-155, EXP-DAT-159]
---

# EXP-DAT-160 B3回灌模型前瞻对照

EXP-DAT-159 回灌标签后，原留出集的目标前20命中数未变；本实验检查它在另一批未查询候选中是否影响选样。固定对照模型为 EXP-DAT-150 和 EXP-DAT-159 的同一随机种子20261811；目标为 B3–B4 的0.57、0.59，两个模型对每个频率各选64个，共用64个随机选样；选样名单在本池 MPB 标签产生前冻结。[已有诊断](../../docs/results/data-provenance/EXP-DAT-159-B3前瞻标签回灌训练.md) · [配置](../../configs/research/exp_dat_160_b3_sequential_prospective.yaml)

用512个与已有开发、冻结评估及在途候选隔离的新母体，经相同的周期场物理引导生成候选；分别检查母体和后代的周期对称近重复。对五个选样组去重并集做81点 MPB，逐目标报告各组64次查询的粗覆盖、粗开隙和重叠；对任一目标粗覆盖候选做密集波矢及空间分辨率复核，报告可靠命中、计算成本和不利结果。只复核粗覆盖候选的两阶段设计可能漏掉粗阴性；模型使用固定单一种子，不能推广为所有种子或生成器命中率。证据保存于 `runs/20261122/EXP-DAT-160_202611221400/`。
