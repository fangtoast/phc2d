---
title: EXP-DAT-060 B7 独立母体扩充
summary: 扩大B7 / 0.57目标引导的不同训练侧母体来源。
page_type: plan
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-056, EXP-DAT-058, EXP-DAT-059]
---

# EXP-DAT-060 B7 独立母体扩充

EXP-DAT-056 的128个新母体后代有4个经密集复核可靠覆盖 B7–B8 / 0.57。为继续补足约40个训练侧目标，从 EXP-DAT-058 的768个独立开发母体中按固定种子不看物理标签抽取512个，沿用 EXP-DAT-056 的引导参数；这些母体曾用于其他带对候选，保持原母系与开发划分，不作为验证或测试结构。[配置](../../configs/research/exp_dat_060_b7_guided_expansion.yaml)

后代与冻结评估池及已有开发候选按40像素周期对齐阈值检查，筛除近匹配后统一执行81点 MPB，对全部 B7 / 0.57 粗覆盖者做密集复核。记录母体、目标、掩膜、求解与数值误差，按不同母系和每母系限额统计，不将变换子体当成新母体。该批和冻结目标评估批分别报告；后续仍须扩大几何族和频率覆盖。
