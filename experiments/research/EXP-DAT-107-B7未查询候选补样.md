---
title: EXP-DAT-107 B7 未查询候选补样
summary: 计算前瞻对照中未选中的候选以补充 B7 开隙数据。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-101, EXP-DAT-105]
---

# EXP-DAT-107 B7 未查询候选补样

EXP-DAT-105 的条件组与随机组在任何本批 MPB 标签前已经固定。本实验取其筛重后候选中未被任一组选择的全部剩余晶胞，执行81点十带 MPB，并对其中 B7 粗开隙者执行密集全 BZ 和分辨率复核，以补充训练侧数据并测量未选中池的覆盖。[配置](../../configs/research/exp_dat_107_b7_unqueried_pool.yaml) · [原对照](EXP-DAT-105-B7独立候选主动选样.md)

保留原始母系、候选与选样哈希，严格排除对照组并集；不以这些新标签更改已经冻结的 EXP-DAT-105 选样。对照组和剩余组分别记录，不把求解后的剩余池用于事后重选模型或重新定义既定对照。物理引导分布、模型筛选造成的剩余池偏置及完整筛查成本均需保留。
