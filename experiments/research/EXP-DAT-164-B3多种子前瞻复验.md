---
title: EXP-DAT-164 B3多种子前瞻复验
summary: 在另一独立候选池复验两个匹配种子的回灌模型与原模型。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-150, EXP-DAT-155, EXP-DAT-159, EXP-DAT-160]
---

# EXP-DAT-164 B3多种子前瞻复验

EXP-DAT-160 的0.57条件下回灌模型、原模型与随机分别有3、2、1个可靠命中，0.59为1、1、0；结果稀少且模型命中重叠。本实验预先固定另外两个匹配训练种子20261812、20261813，在另一独立候选池复验原模型与回灌模型，分别对0.57和0.59各选64个候选；四个模型共用64个随机候选。[已有对照](../../docs/results/data-provenance/EXP-DAT-160-B3回灌模型前瞻粗筛.md) · [配置](../../configs/research/exp_dat_164_b3_multiseed_prospective.yaml)

对512个新母体及引导后代筛查历史、冻结评估与在途结构的周期对称近重复；在本池 MPB 标签产生前冻结九组选样。对去重并集做81点十带 MPB，对任一目标粗覆盖的候选进行密集波矢和分辨率复核，按模型、种子和目标报告每组64次查询的可靠命中、重叠与不利结果。

这是同一候选池的配对多种子复验，结果不能视作多个独立候选池或生成器筛选前命中率；仅复核粗覆盖者可能遗漏粗阴性。证据保存于 `runs/20261122/EXP-DAT-164_202611221440/`。

九组各64次查询已在粗算前冻结，去重后的245个候选完成粗算，31个粗覆盖对象进入密集复核。[粗筛结果](../../docs/results/data-provenance/EXP-DAT-164-B3多种子前瞻粗筛.md)

精细复核后0.57回灌模型两种子各5/64，原模型为3/64和4/64，随机为0/64；0.59均为0/64。[复核结果](../../docs/results/data-provenance/EXP-DAT-164-B3多种子前瞻粗筛.md)
