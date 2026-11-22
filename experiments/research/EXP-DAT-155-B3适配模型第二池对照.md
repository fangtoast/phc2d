---
title: EXP-DAT-155 B3适配模型第二池对照
summary: 在第二个独立候选池重复适配模型与随机选样对照。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-146, EXP-DAT-150, EXP-DAT-151, EXP-DAT-153, EXP-DAT-154]
---

# EXP-DAT-155 B3适配模型第二池对照

EXP-DAT-151 的适配模型在单个新池中，0.57和0.59条件组经密集复核分别确认3个和2个目标命中，随机组为2个和0个；命中稀疏。本实验沿用完全相同的冻结模型，在另一批独立母体上重复两个频率及共享随机对照。[已有对照](../../docs/results/data-provenance/EXP-DAT-151-B3适配后前瞻粗筛.md) · [配置](../../configs/research/exp_dat_155_b3_second_pool.yaml)

生成512个新开发母体，在0.57和0.59各引导256个；与历史训练、验证、测试以及并行候选筛查周期对称近重复。冻结模型的两个条件组及随机组各64个，均在本池 MPB 标签产生前确定；对选中并集做81点 MPB，对任一目标粗覆盖候选做密集全布里渊区及分辨率复核，报告查询预算、重叠、可靠命中和所有不利结果。

这是同一固定模型的另一单池对照，不将多池结果相加当作所有频率或形貌普遍性能，也不是生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-155_202611221310/`。

81点粗筛中两个条件组分别高于对应频率的随机组；21个不同粗覆盖候选密集复核后，0.57条件组和随机组均为2/64，0.59条件组和随机组均为0/64。[粗筛结果](../../docs/results/data-provenance/EXP-DAT-155-B3第二池前瞻粗筛.md)
