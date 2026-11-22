---
title: EXP-DAT-169 B3增量回灌对照
summary: 对照加入两轮前瞻查询标签后的带边预测与目标排序。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-159, EXP-DAT-160, EXP-DAT-164, EXP-DAT-167]
---

# EXP-DAT-169 B3增量回灌对照

EXP-DAT-167 的B3 / 0.59前瞻对照未显示模型优于随机。本实验向 EXP-DAT-159 训练数据追加 EXP-DAT-160 和164中已查询的全部独立开发晶胞的81点十带标签，包括不开隙样本；保留原划分，按三个匹配种子、相同模型和训练参数重新训练，并与 EXP-DAT-159 模型比较。[负结果](../../docs/results/data-provenance/EXP-DAT-167-B3带边修正前瞻对照.md) · [配置](../../configs/research/exp_dat_169_b3_incremental_labels.yaml)

核验候选、来源、母系和掩膜，保持原验证集及 EXP-DAT-167 候选池不参与训练。分别报告原102个留出晶胞的81点带边误差、开隙检出、误报和目标前20排序，以及 EXP-DAT-167 已计算的146个候选上的对应诊断；对其中已密集复核对象另外报告可靠0.59命中。新旧模型使用相同诊断对象并保留所有种子和不利结果。

EXP-DAT-167 的146个候选由旧模型与随机方法预选，其密集复核仅包含粗覆盖对象；结果是选择偏倚下的事后诊断，不是无偏测试。需要在新的独立候选池冻结模型和同预算随机对照、再用 MPB 复核，才能判断前瞻选样收益；不将模型选样误称为生成器筛选前命中率。证据保存在 `runs/20261123/EXP-DAT-169_202611230200/`。

匹配种子的回灌模型带边误差及粗排序变化不一，已知密集可靠命中未显示一致改善。[诊断结果](../../docs/results/data-provenance/EXP-DAT-169-B3增量回灌对照.md)
