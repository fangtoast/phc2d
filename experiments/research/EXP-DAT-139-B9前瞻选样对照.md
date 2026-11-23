---
title: EXP-DAT-139 B9前瞻选样对照
summary: 在独立B9候选池比较冻结带边模型的条件选样和随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-127, EXP-DAT-133, EXP-DAT-135, EXP-DAT-138]
---

# EXP-DAT-139 B9前瞻选样对照

在 B9–B10 开发侧缺口上，检验此前用于 B8 的冻结九带对带边模型能否提高目标频率选样效率；这是跨带对应用的前瞻对照，并不假设模型有效。[配置](../../configs/research/exp_dat_139_b9_prospective.yaml) · [B8对照](../../docs/results/data-provenance/EXP-DAT-133-B8第二池前瞻粗筛.md)

生成512个新开发母体，在0.86和0.90各引导256个。与历史、并行和冻结评估母体与后代筛查近重复；在本池 MPB 标签产生前，使用 EXP-DAT-127 冻结模型的第一轮权重固定两个频率条件组选样及共用随机组各64个。对选中并集做81点 MPB，对任一目标粗覆盖候选做密集全布里渊区及分辨率复核，记录重叠、可靠命中、物理查询和计算成本及全部不利结果。

单池及稀疏命中不足以证明一般化，也不代表生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-139_202611221030/`。

两个目标组各有1个粗覆盖候选，随机组两个频率均为0；密集复核确认0.86条件组的1个命中，0.90候选未通过。[对照结果](../../docs/results/data-provenance/EXP-DAT-139-B9前瞻选样粗筛.md)
