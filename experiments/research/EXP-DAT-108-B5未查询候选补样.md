---
title: EXP-DAT-108 B5 未查询候选补样
summary: 计算前瞻对照中未选中的候选以补充 B5 开隙数据。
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
related_results: [EXP-DAT-103]
---

# EXP-DAT-108 B5 未查询候选补样

EXP-DAT-103 的条件组与随机组在本批 MPB 标签前固定。取其筛重候选中未被任一组选择的348个晶胞，执行81点十带 MPB，并对 B5 粗开隙者执行密集全 BZ 与分辨率复核，补充开发数据。[配置](../../configs/research/exp_dat_108_b5_unqueried_pool.yaml) · [原对照](EXP-DAT-103-B5独立候选主动选样.md)

保留母系、候选与选样哈希，严格排除已选并集。此补样方案在原对照的密集结果可见后制定，不能作为独立预注册的主动学习比较，也不改变原对照。候选受物理引导及选样排除影响，逐候选保存失败与求解成本；评估冻结结构不进入开发集。
