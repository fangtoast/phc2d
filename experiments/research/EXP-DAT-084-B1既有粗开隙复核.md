---
title: EXP-DAT-084 B1 既有粗开隙复核
summary: 复用多批已计算候选的 B1 粗带边补充开发晶胞。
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
related_results: [EXP-DAT-062, EXP-DAT-063, EXP-DAT-067, EXP-DAT-076, EXP-DAT-084]
---

# EXP-DAT-084 B1 既有粗开隙复核

从四批已有81点 MPB 候选中，排除已入库、已复核和正在复核的晶胞；按记录母系最多保留一个采样带隙大于0.002的 B1 候选。盘点得到94条不同记录母系，其中85条未出现在当前开发集母系列表中。[候选盘点](../../runs/20261121/EXP-DAT-058_202611211950/b1_reuse_audit.json)

对候选独立执行 B1 密集全 BZ 与空间分辨率复核，记录原始来源、母系、原粗标签和物理谱。参考频率0.30只用于记录覆盖，连续调频以各结构的认证带边为准。[配置](../../configs/research/exp_dat_084_b1_existing_coarse_replay.yaml)

这些候选经不同目标引导和粗开隙预选；粗标签不代表稳定开隙，复核留存也不是随机结构或生成器的命中率。

复核和合并结果见 [B1粗开隙复核结果](../../docs/results/data-provenance/EXP-DAT-084-B1粗开隙复核结果.md)。
