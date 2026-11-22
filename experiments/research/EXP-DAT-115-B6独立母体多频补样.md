---
title: EXP-DAT-115 B6 独立母体多频补样
summary: 使用新独立母体补充 B6 多频带开发结构。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-093, EXP-DAT-112, EXP-DAT-113, EXP-DAT-114]
---

# EXP-DAT-115 B6 独立母体多频补样

针对 B6–B7 开发结构与频率覆盖不足，生成1,024个新的独立周期场母体，按固定规则各256个分别引导至0.63、0.65、0.67、0.69。复用既定 PWE 配置，记录母体及后代，母体与后代均与开发集、全部冻结评估候选及并行开发候选执行近重复检查；只允许后代与自身母体匹配。通过筛查的后代执行81点十带 MPB，B6 粗开隙候选执行密集波矢及分辨率复核。[配置](../../configs/research/exp_dat_115_b6_frequency_fields.yaml)

四个频率是数据探索条件，并不假定每个频率都可实现。保留失败、母系、完整物理结果及计算开销，不将物理引导池的通过率当作生成器命中率。固定评估结构不得参与开发数据或参数调整。
