---
title: EXP-DAT-146 B3前瞻选样对照
summary: 在独立B3候选池比较冻结带边模型的条件选样与随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-127, EXP-DAT-139, EXP-DAT-142, EXP-DAT-144]
---

# EXP-DAT-146 B3前瞻选样对照

EXP-DAT-142 在 B3–B4 / 0.57 和0.59找到稀疏可靠命中。本实验在全新独立母体池上检验此前用于 B8 的冻结九带对带边模型能否提高这两个频率的选样效率；结果不预设方向。[配置](../../configs/research/exp_dat_146_b3_prospective.yaml) · [已有B3复核](../../docs/results/data-provenance/EXP-DAT-142-B3空白频率粗筛.md)

生成512个新开发母体，在0.57和0.59各引导256个，与历史、并行和冻结评估母体及后代筛查近重复；在本池任何 MPB 标签产生前，使用 EXP-DAT-127 冻结模型的第一轮权重固定两个频率条件组及共用随机组各64个。对选中并集做81点 MPB，对任一目标粗覆盖候选做密集全布里渊区和分辨率复核，记录选样重叠、可靠命中、物理查询和计算成本及全部不利结果。

单池和稀疏命中不足以证明一般化，也不代表生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-146_202611221140/`。

密集复核后0.57条件组确认0个、随机组2个可靠命中，0.59条件组及随机组均未确认命中；12个不同目标粗覆盖候选中7个保持开隙。[选样结果](../../docs/results/data-provenance/EXP-DAT-146-B3前瞻选样粗筛.md)
