---
title: EXP-DAT-167 B3带边修正前瞻对照
summary: 在独立候选池测试上带边固定修正是否改善0.59选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-151, EXP-DAT-155, EXP-DAT-160, EXP-DAT-164]
---

# EXP-DAT-167 B3带边修正前瞻对照

四批事后诊断中，粗覆盖0.59的已选样本的密集上带隙边平均比粗算低约0.011；这是样本选择后观察到的现象。本实验在新候选池前瞻测试固定修正：同一个冻结 B3 模型，一组直接按0.59预测裕量选64个，一组先将预测上带隙边减0.01再按相同裕量选64个，共享随机组64个。[跨批诊断](../../runs/20261122/EXP-DAT-164_202611221440/cross_pool_edge_diagnostic.json) · [配置](../../configs/research/exp_dat_167_b3_edge_correction_prospective.yaml)

先生成512个独立开发母体并统一引导至0.59，母体和后代筛查既有开发、冻结评估与并行候选的周期对称近重复。全部组及模型哈希、固定修正值和名单在本池 MPB 前冻结；并集做81点 MPB，对粗覆盖0.59候选做密集波矢与分辨率复核。以各组原始64次查询为分母报告可靠命中、重叠及不利结果。

修正值来自既有数据，需由本独立池检验；不能把粗筛或单池结果当作生成器筛选前命中率。仅复核粗覆盖者可能遗漏粗阴性。证据保存于 `runs/20261123/EXP-DAT-167_202611230010/`。

本池三组各64次查询的密集复核可靠命中均为同一个晶胞；固定修正没有显示优势。[复核结果](../../docs/results/data-provenance/EXP-DAT-167-B3带边修正前瞻对照.md)
