---
title: EXP-DAT-125 B5多频独立场补样
summary: 以独立母体和四个频率补充B5开发侧带隙候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-103, EXP-DAT-119, EXP-DAT-124]
---

# EXP-DAT-125 B5多频独立场补样

B5–B6 在当前全局唯一掩膜配额计算中只可分配419个开发晶胞，距800个仍有缺口；历史库存对部分目标频率的粗覆盖很少。本实验生成1,024个独立开发母体，按0.62、0.64、0.66、0.68分为四组各256个，使用固定 PWE 参数引导生成二值候选。[配置](../../configs/research/exp_dat_125_b5_frequency_fields.yaml) · [现有配额](../../runs/20261122/EXP-DAT-119_202611220710/mixed_v31_quota_assignment.json)

母体和后代均与已用开发、在算与全部冻结评估候选筛重；保留自身母体邻近记录。对通过筛查的候选做81点 MPB，再对 B5 粗开隙者做密集全 BZ 与分辨率复核，分组保留粗开隙、稳定开隙、可靠目标覆盖和成本。只有合格开发结构可以合并；固定引导不代表生成器筛选前命中率或频率可行域。预期证据保存在 `runs/20261122/EXP-DAT-125_202611220810/`。

196个粗开隙候选密集复核保留129个稳定开隙，已完成开发集合并审计。[结果](../../docs/results/data-provenance/EXP-DAT-125-B5多频独立场粗筛.md) · [合并审计](../../runs/20261122/EXP-DAT-125_202611220810/overlay_validation.json)
