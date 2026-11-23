---
title: EXP-DAT-088 B7 其他频段粗开隙复核
summary: 复用 B7 已有全带边，补充0.57以外的稳定开隙晶胞。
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
related_results: [EXP-DAT-064, EXP-DAT-088]
---

# EXP-DAT-088 B7 其他频段粗开隙复核

EXP-DAT-064 已完成1022个候选的81点 MPB，先前对覆盖0.57的候选做过密集复核。排除已复核或已入库对象后，271个不同记录母系的剩余候选在 B7 的采样带隙大于0.005，但没有粗覆盖0.57。按粗带隙中点均匀选择最多256个，以补充其他频段。[配置](../../configs/research/exp_dat_088_b7_existing_coarse_replay.yaml) · [先前结果](../../docs/results/data-provenance/EXP-DAT-064-B7独立母体粗筛.md)

候选先与当前开发集和在算批次按周期平移、D4 对称和40像素阈值筛重，并继承来源批次的完整近重复检查；隔离新发现的匹配。其余候选独立执行 B7 密集全 BZ 和分辨率复核，保留原始母系、频谱和数值误差；每个晶胞只计一次。0.57仅为参考频率，此批不得声称能够补充其覆盖。

筛重与复核结果见 [B7其他频段复核结果](../../docs/results/data-provenance/EXP-DAT-088-B7其他频段复核结果.md)。
