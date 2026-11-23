---
title: EXP-DAT-078 既有结构跨带对复核
summary: 对已有晶胞频谱中可能存在的 B6 开隙重新进行独立误差复核。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-073, EXP-DAT-076]
---

# EXP-DAT-078 既有结构跨带对复核

开发集 v66 中，非 B6 主带对晶胞的已存频谱有144个显示 B6 采样正开隙，其中90个采样带宽大于0.005。这只是候选统计：原有数值误差是针对各自的主带对，不能直接用于认证 B6。[候选统计](../../runs/20261121/EXP-DAT-058_202611211950/cross_band_v66_candidates.json)

按已有频谱的多个目标频率与开隙大小选择64个不同记录母系的开发晶胞，对 B6 再执行密集全 BZ 和空间分辨率 MPB，保留原晶胞标识、来源、谱系及两个独立求解证据。[配置](../../configs/research/exp_dat_078_cross_band_b6_replay.yaml)

本实验新增的是既有几何的带对标签，不能增加不同结构总数。多带对覆盖格式保留每个新带对独立的频谱、误差及来源；分配和数据整理使用所选带对自己的带边，并保持单晶胞只分配一次。基础开发集在求解期间扩充后，覆盖时核验了原始快照与新版本中的几何、谱系和划分。[覆盖程序](../../src/phc2d/data/gap_verified_overlay.py) · [端到端测试](../../tests/test_gap_verified_overlay.py) · [真实复核与合并结果](../../docs/results/data-provenance/EXP-DAT-078-B6跨带对复核结果.md)
