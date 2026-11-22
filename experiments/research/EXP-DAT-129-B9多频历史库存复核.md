---
title: EXP-DAT-129 B9多频历史库存复核
summary: 复核开发侧历史B9带隙库存以补充不同频率的可靠结构。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-120, EXP-DAT-123]
---

# EXP-DAT-129 B9多频历史库存复核

B9–B10 的开发数据和多个频率仍有缺口；历史81点库存中在 0.76、0.80、0.84、0.88 各有粗覆盖候选，先排除已使用数据，再按频率各取最多32个进行密集复核。[配置](../../configs/research/exp_dat_129_b9_stock_expansion.yaml) · [历史库存复核结果](../../docs/results/data-provenance/EXP-DAT-123-B8与B9库存多频复核.md)

候选与已有开发结构、并行任务及冻结评估母体和后代进行近重复筛查，逐候选保存来源、校验和及排除结果；对通过筛查者计算多层全布里渊区采样和分辨率复核。按频率报告实际输入、稳定开隙和可靠目标覆盖，合入前检查母系、划分与全带边证据。该库存经过历史筛选，所得命中率不代表随机结构或生成器的命中率。运行证据保存在 `runs/20261122/EXP-DAT-129_202611220850/`。

四组128个候选经密集复核得到79个稳定开隙，已完成开发集合并审计。[复核结果](../../docs/results/data-provenance/EXP-DAT-129-B9多频库存复核.md) · [合并审计](../../runs/20261122/EXP-DAT-129_202611220850/overlay_validation.json)
