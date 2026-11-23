---
title: EXP-DAT-085 B6 独立候选池主动选样复验
summary: 以第二个独立候选池复验 B6 主动选样相对随机选样的效果。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-075, EXP-DAT-076, EXP-DAT-085]
---

# EXP-DAT-085 B6 独立候选池主动选样复验

EXP-DAT-076 的单池前瞻结果中，模型组和随机组各64次查询均有16个81点粗开隙，尚不能判断模型是否有稳定优势。本实验固定同一组三个 EXP-DAT-075 检查点、相同预测聚合和各64次查询预算，用独立随机种子产生第二个256母体开发候选池；不根据本批 MPB 结果改变模型、选样或 PWE 参数。[配置](../../configs/research/exp_dat_085_b6_second_pool_acquisition.yaml) · [首池结果](../../docs/results/data-provenance/EXP-DAT-076-B6前瞻粗筛.md)

先按周期平移和正方晶格对称、40像素阈值筛查新母体与已有开发及冻结评估参考；每个母体按固定 B6 / 0.67 的 PWE 参数产生一个二值后代。后代再与全部参考、新母体及彼此筛查：仅允许与自身母体匹配，其他近匹配隔离。固定剩余候选、种子、模型分数及两组选样后，查询两组并集的81点 MPB 全带边；对粗开隙并集进行密集复核。

分别报告模型和随机两组粗开隙、稳定开隙、可靠覆盖0.67、组间重叠、计算成本，以及与首池的分池结果。0.67是固定物理提案和附加观察目标，分类器训练目标为 B6 是否开隙；本实验不能证明模型已学习连续目标频率。记录母系与近重复阈值不能证明独立形貌类别。

两组粗筛和密集复核结果见 [B6第二池对照](../../docs/results/data-provenance/EXP-DAT-085-B6第二池粗筛.md)。
