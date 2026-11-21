---
title: EXP-DAT-093 B6 改进预测器前瞻对照
summary: 在未查询候选上测试带边预测器的频率条件选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-090, EXP-DAT-092, EXP-DAT-093]
---

# EXP-DAT-093 B6 改进预测器前瞻对照

EXP-DAT-090 的简单 CNN 频率选样在新池中未超过随机，EXP-DAT-092 的未加权 ConvNeXt 在开发回放中较好。本实验固定其首个登记种子20261311的第一轮三个检查点；这些模型只使用 EXP-DAT-089 的初始训练数据，未使用 EXP-DAT-090 物理标签。[配置](../../configs/research/exp_dat_093_b6_convnext_residual_prospective.yaml) · [回放对照](../../docs/results/data-provenance/EXP-DAT-092-B6带边预测器对照.md)

从 EXP-DAT-090 的512个候选中排除已查询的163个，冻结剩余349个未查询晶胞。同一模型集合预测一次全池带边，分别针对0.65、0.67及随机各选64个，固定各组、交集与来源后再求解并集的81点 MPB；对任一目标粗覆盖的并集做密集全 BZ 和分辨率复核。记录组间交叉覆盖和全部未命中结果，不为改变结果重新挑模型或种子。

该池在之前的前瞻试验后按未选中条件形成，分布受旧选样规则影响；虽然本批晶胞的 MPB 标签在固定选样前未知，结论仅限该剩余池。模型和策略是在看到前述回放及前瞻结果后选定，不能与从未接触过的全新盲测等同，也不构成生成器筛选前命中率。

另对 EXP-DAT-090 已查询的163个晶胞做事后共同样本诊断，比较两个模型对相同粗物理带边的误差；该诊断使用已观察标签，不能当作新前瞻对照。

复核结果见 [EXP-DAT-093 结果](../../docs/results/data-provenance/EXP-DAT-093-B6改进预测器前瞻粗筛.md)。
