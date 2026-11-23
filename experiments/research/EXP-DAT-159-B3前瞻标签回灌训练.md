---
title: EXP-DAT-159 B3前瞻标签回灌训练
summary: 检查两轮选样的粗带边标签能否改善B3预测。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-149, EXP-DAT-150, EXP-DAT-151, EXP-DAT-155]
---

# EXP-DAT-159 B3前瞻标签回灌训练

EXP-DAT-155 中冻结模型的可靠命中未超过随机选样。本实验将 EXP-DAT-151 和 EXP-DAT-155 已查询的全部不同开发晶胞的81点带边标签，无论开隙与否，回灌到 EXP-DAT-149 的训练集；保留原验证划分，按同种子、同训练参数与 EXP-DAT-150 的无正例加权模型对照。[对照结果](../../docs/results/data-provenance/EXP-DAT-155-B3第二池前瞻粗筛.md) · [配置](../../configs/research/exp_dat_159_b3_sequential_labels.yaml)

核验来源、掩膜和母系不重复，以及新增数据与原验证集隔离；按三个种子训练，报告原有102个留出 B3 母系上的带边误差、开隙检出和目标裕量排序。新增标签来自模型与随机策略的已查询并集，分布有选择偏差；本实验只能诊断训练变化，任何主动学习收益都须在新候选池中预先冻结选样、与同预算随机基线对比并用 MPB 复核。证据保存于 `runs/20261122/EXP-DAT-159_202611221350/`。

三个种子在原留出集上的目标前20粗覆盖数未变，带边误差及误报有升有降。[比较结果](../../docs/results/data-provenance/EXP-DAT-159-B3前瞻标签回灌训练.md)
