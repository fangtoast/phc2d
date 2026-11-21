---
title: EXP-DAT-028 B3目标母体变形
summary: 围绕三个已复核覆盖0.46的B3母体生成并筛选周期变形。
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
related_results: [EXP-DAT-023]
---

# EXP-DAT-028 B3目标母体变形

围绕EXP-DAT-023中可靠覆盖 B3–B4 / 0.46 的3个已复核母体，各生成32个不同周期边界偏移或平滑周期位移变体。每个变体记录母体、随机参数、掩膜与物理复核哈希；与已计算的512结构开发池及当前已复核开发集合做周期平移和D4等价检查。

96个变体先运行r64、9×9全BZ十带MPB，目标命中再经密集采样和分辨率复核。按每条母系报告候选数、粗筛及可靠命中数；这三条母系全部属于开发侧，变体数量不能当成独立母系数。[配置](../../configs/research/exp_dat_028_b3_046_neighbors.yaml)
