---
title: EXP-DAT-051 物理引导其他频率带隙复核
summary: 复核物理引导候选中不覆盖原目标的B3粗开隙结构。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-047, EXP-DAT-048, EXP-DAT-049]
---

# EXP-DAT-051 物理引导其他频率带隙复核

从 EXP-DAT-047、048、049 的已求解二值候选中，分别选取在81点上 B3–B4 开隙但不覆盖各自原目标频率的全部15、45、32个晶胞。目标覆盖的候选已在各自实验中另行复核，本实验不重复计算；对这92个晶胞执行相同的密集全BZ及分辨率协议，保留稳定带隙和实际带边以扩展其他频率覆盖。[配置](../../configs/research/exp_dat_051_pwe_other_gaps.yaml)

选样使用已知粗频谱，全部为开发侧。每个结构记录原始独立场种子和变形来源，不能当作随机采样命中率或独立生成器评估。
