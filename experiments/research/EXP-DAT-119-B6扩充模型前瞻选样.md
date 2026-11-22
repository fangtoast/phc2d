---
title: EXP-DAT-119 B6 扩充模型前瞻选样
summary: 在新独立母体上比较扩充标签模型的频率选样和随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-090, EXP-DAT-115, EXP-DAT-118]
---

# EXP-DAT-119 B6 扩充模型前瞻选样

EXP-DAT-118 的扩充标签回放在两个目标频率的三个种子上均超过随机选样，但此前另一模型在新候选上失败。本实验固定 EXP-DAT-118 预先登记的首个目标选样模型及第一轮检查点，在新候选池前瞻比较，检验回放优势能否复现。[配置](../../configs/research/exp_dat_119_b6_independent_acquisition.yaml) · [回放结果](../../docs/results/data-provenance/EXP-DAT-118-B6扩充标签频率选样回放.md)

生成512个开发母体，各256个用固定 PWE 参数引导至0.65和0.67；将母体和后代与已有开发数据、在算候选以及冻结评估母体和后代筛重。使用同一固定模型预测候选池，两个频率各选64个，共用64个随机选样；在任何本池 MPB 标签产生前冻结选样、模型及数据哈希。对三组并集做81点 MPB，并对任一目标粗覆盖的并集做密集全 BZ 与分辨率复核。

分别报告每组交叉频率覆盖、粗开隙、可靠覆盖、组间重叠与计算成本。未密集复核的粗筛未覆盖候选不能据此视为物理不可行。此单池比较检验固定引导分布下主动选样效率，不是生成器筛选前命中率，也不能单独证明九带对和连续频率泛化。[前瞻对照结果](../../docs/results/data-provenance/EXP-DAT-119-B6扩充模型前瞻对照.md)
