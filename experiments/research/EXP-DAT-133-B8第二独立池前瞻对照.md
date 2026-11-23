---
title: EXP-DAT-133 B8第二独立池前瞻对照
summary: 在第二个新母体池复验B8固定模型的条件选样与随机对照。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-127, EXP-DAT-128, EXP-DAT-132]
---

# EXP-DAT-133 B8第二独立池前瞻对照

EXP-DAT-128 在首个新候选池中，两个 B8 频率条件组各查询64个并密集确认1个目标命中，共用随机组均为0；结果较稀疏，需使用第二个独立母体池复验。[首次对照](../../docs/results/data-provenance/EXP-DAT-128-B8前瞻对照粗筛.md) · [配置](../../configs/research/exp_dat_133_b8_second_prospective.yaml)

生成512个新开发母体，0.80和0.84各引导256个，并与历史、在算候选及冻结评估母体和后代筛查近重复。保持 EXP-DAT-128 同一冻结模型及第一轮权重，在本池 MPB 标签产生前固定两个条件组及共用随机组各64个；对并集做81点 MPB，对任一目标粗覆盖候选做密集全布里渊区及分辨率复核。记录选样重叠、查询成本、各频率可靠命中和全部不利结果。

两池仍不能证明全部几何分布或连续频率泛化；粗筛未覆盖的结构不全部密集复核，不能据此断言物理不可行。该实验评估选样，不是生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-133_202611220930/`。

第二池粗覆盖的7个结构已完成密集复核，0.80条件组确认2个目标命中、随机1个；0.84条件组确认2个、随机0个。[对照结果](../../docs/results/data-provenance/EXP-DAT-133-B8第二池前瞻粗筛.md)
