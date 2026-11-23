---
title: EXP-DAT-173 B1独立场直接筛选
summary: 用独立周期随机场和MPB直接筛选B1稳定开隙，补充历史库存不足。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-098, EXP-DAT-162, EXP-DAT-168, EXP-DAT-170, EXP-DAT-171, EXP-DAT-172]
---

# EXP-DAT-173 B1独立场直接筛选

混合集 v40 的 B1 开发唯一分配缺36个；EXP-DAT-170 已完成的54个 B1 历史候选中只有9个稳定开隙。EXP-DAT-098 中多数物理引导后代与母体相同，本实验直接生成1024个独立周期随机场，以开发侧为唯一用途，筛重后逐个执行81点十带 MPB，再对所有 B1 粗开隙候选执行密集波矢与分辨率复核。[此前诊断](../../docs/results/data-provenance/EXP-DAT-098-B1多频率粗筛.md) · [当前缺口](../../docs/results/data-provenance/EXP-DAT-162-混合集v40审计.md) · [配置](../../configs/research/exp_dat_173_b1_independent_fields.yaml)

筛查历史开发、冻结评估及在途候选的周期对称近重复；EXP-DAT-171 后代筛查同时纳入本批候选。记录每步结构数、计算时间、稳定开隙和可靠频率覆盖；合并时再次校验掩膜、母系与划分。候选不按目标频率条件生成，实际分布由物理结果决定，不将结果解释为生成器或主动学习的条件命中率。

证据保存在 `runs/20261123/EXP-DAT-173_202611230600/`。

1,024个候选完成粗筛，165个 B1 粗开隙对象经密集复核后64个保持稳定开隙；最终并库数量由划分审计确定。[筛选结果](../../docs/results/data-provenance/EXP-DAT-173-B1独立场粗筛.md)
