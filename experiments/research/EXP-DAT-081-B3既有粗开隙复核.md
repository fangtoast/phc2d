---
title: EXP-DAT-081 B3 既有粗开隙复核
summary: 复用 B3 主动学习候选的81点结果，补充其他频率开隙。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-062, EXP-DAT-081]
---

# EXP-DAT-081 B3 既有粗开隙复核

EXP-DAT-062 的256个开发候选均已有81点 MPB，先前只密集复核了粗覆盖0.46的51个。排除已复核及已入库结构后，88个不同记录母系的候选在 B3–B4 的采样带隙大于0.002，其中51个粗覆盖0.44。[候选盘点](../../runs/20261121/EXP-DAT-062_202611212030/unreplayed_b3_audit.json)

对这88个结构执行 B3 的密集全 BZ 和空间分辨率复核，保留原母系和谱系；0.44为参考频率，连续频率覆盖由最终认证带边确定。[配置](../../configs/research/exp_dat_081_b3_existing_coarse_replay.yaml)

候选经过 PWE 引导和粗开隙预选，0.002不是数值误差门，粗覆盖也不是最终可靠覆盖；结果不得作为随机结构或生成器的命中率。

复核与合并结果见 [B3粗开隙复核结果](../../docs/results/data-provenance/EXP-DAT-081-B3粗开隙复核结果.md)。
