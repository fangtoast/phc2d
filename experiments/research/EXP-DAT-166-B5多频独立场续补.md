---
title: EXP-DAT-166 B5多频独立场续补
summary: 用独立周期场补充B5开发侧低频区域与结构数量。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-141, EXP-DAT-161, EXP-DAT-162, EXP-DAT-163, EXP-DAT-164, EXP-DAT-165]
---

# EXP-DAT-166 B5多频独立场续补

当前每带对800个开发晶胞的全局唯一分配中，B5–B6 缺119个。预先生成1024个新开发母体，按0.60、0.62、0.64、0.66四个探索频率各分配256个；使用与 EXP-DAT-141 相同的固定周期场物理引导。[当前配额](../../runs/20261122/EXP-DAT-161_202611221410/mixed_v37_validation.json) · [已有结果](../../docs/results/data-provenance/EXP-DAT-141-B5多频独立场粗筛.md) · [配置](../../configs/research/exp_dat_166_b5_independent_fields.yaml)

母体与后代分别筛查历史开发、冻结评估和在途候选的周期对称近重复；通过者做81点十带 MPB，对 B5 粗开隙候选密集复核全布里渊区及空间分辨率，逐频率报告稳定开隙和可靠目标覆盖。合并前核验掩膜、母系与数据划分。

0.60在前一批未得到目标覆盖，保留为预定探索组；零命中不构成不可行证明。固定物理引导和粗筛后的结果不代表生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-166_202611221500/`。

1024个后代粗算完成；225个粗开隙候选密集复核后144个保持稳定开隙，尚待合并审计。[复核结果](../../docs/results/data-provenance/EXP-DAT-166-B5多频独立场粗筛.md)
