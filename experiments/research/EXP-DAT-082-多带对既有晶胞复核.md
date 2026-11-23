---
title: EXP-DAT-082 多带对既有晶胞复核
summary: 复核已有晶胞在 B1、B4、B8、B9 的潜在其他带对开隙。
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
related_results: [EXP-DAT-078, EXP-DAT-080, EXP-DAT-082]
---

# EXP-DAT-082 多带对既有晶胞复核

开发集 v68 的非主带对频谱中，B1、B4、B8、B9 采样带宽超过0.005的候选分别来自22、187、63、152条记录母系；这些数值尚未经过对应带对的独立误差复核。[候选盘点](../../runs/20261121/EXP-DAT-058_202611211950/cross_band_v68_all_candidates.json)

每带对先按记录母系各取一个最大采样带隙候选，再按带隙中点均匀选择22、64、60、64个晶胞并独立密集 MPB。参考频率用于记录该频率是否覆盖，完整带边用于后续连续调频。[配置](../../configs/research/exp_dat_082_multiband_existing_replay.yaml)

同一晶胞可以在不同带对重复被选中并独立复核；结果增加经认证的带对标签，不能当成新增晶胞。合并时分别核验原始快照与当前数据的几何、谱系、划分及各带对独立频谱。

复核与合并结果见[多带对晶胞复核结果](../../docs/results/data-provenance/EXP-DAT-082-多带对晶胞复核结果.md)。
