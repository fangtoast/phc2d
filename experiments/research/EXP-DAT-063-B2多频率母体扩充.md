---
title: EXP-DAT-063 B2 多频率母体扩充
summary: 扩大B2训练母体并探索相邻频率的覆盖。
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
related_results: [EXP-DAT-058, EXP-DAT-061, EXP-DAT-062]
---

# EXP-DAT-063 B2 多频率母体扩充

EXP-DAT-058 在 B2–B3 / 0.40 的56个粗覆盖候选中得到42个密集可靠覆盖，适合继续扩充母体。从独立随机场新建1,024个开发母体，按固定顺序分成0.38、0.40、0.42、0.44四组各256个，使用 EXP-DAT-058 的固定 PWE 设置；0.40、0.42是已有阶段锚点，0.44已有少量覆盖，0.38是邻近探索点，不预设可行性或作为最终支持范围。[配置](../../configs/research/exp_dat_063_b2_guided_expansion.yaml)

母体和后代与既有冻结评估及批内对象先做40像素周期对齐近重复筛查；对合格二值后代统一执行81点全 BZ MPB，按目标组统计粗开隙及目标覆盖，对粗覆盖者进行密集复核。保留谱系、边界和数值误差；只计经复核的不同晶胞，不能以频率标签数替代结构数。失败频率保留证据并调整下一轮方案。
