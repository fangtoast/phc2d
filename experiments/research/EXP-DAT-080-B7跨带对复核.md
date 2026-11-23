---
title: EXP-DAT-080 B7 跨带对复核
summary: 对已有晶胞的其他带对频谱中可能的 B7 开隙进行独立复核。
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
related_results: [EXP-DAT-078, EXP-DAT-080]
---

# EXP-DAT-080 B7 跨带对复核

开发集 v67 中，非 B7 主带对晶胞有126个在已存采样点上显示大于0.005的 B7 带隙，来自99条记录母系；这些候选在0.57附近没有采样覆盖，不能作为0.57的已验证数据。[九带对候选盘点](../../runs/20261121/EXP-DAT-058_202611211950/cross_band_v67_all_candidates.json)

每条母系保留采样带隙最大的一个候选，再沿采样带隙中点排序均匀选择64个，对 B7 独立执行密集全 BZ 和分辨率复核；0.72仅为参考频率，可靠覆盖以各自认证带边为准。[配置](../../configs/research/exp_dat_080_cross_band_b7_replay.yaml)

原谱误差针对其他主带对，候选不能直接视为已验证。通过者仅增加已有几何的 B7 认证，不增加独立晶胞数；须保留每带对独立频谱与误差，并防止同一几何或母系跨划分。

复核与合并结果见 [EXP-DAT-080 B7跨带对复核结果](../../docs/results/data-provenance/EXP-DAT-080-B7跨带对复核结果.md)。
