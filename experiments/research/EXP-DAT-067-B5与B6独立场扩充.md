---
title: EXP-DAT-067 B5 与 B6 独立场扩充
summary: 使用已锁定的开发母体探索 B5 和 B6 的稀缺频率。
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
related_results: [EXP-DAT-058, EXP-DAT-064]
---

# EXP-DAT-067 B5 与 B6 独立场扩充

EXP-DAT-058 的 B5、B6 各目标粗覆盖较少。复用 EXP-DAT-064 中1,024个已锁定的开发随机场母体，分为 B5 / 0.64、B5 / 0.66、B6 / 0.67、B6 / 0.70 四组，各256个，使用一致的 PWE 引导生成二值后代。[配置](../../configs/research/exp_dat_067_b5_b6_guided.yaml)

母体此前已与冻结评估参考做近重复筛查；新后代还须与冻结评估、其他开发候选及批内对象筛查。允许后代与其自身开发母体相近并保持相同谱系，隔离其他近重复。合格候选执行81点全 BZ MPB，粗覆盖者再做密集复核，记录与 EXP-DAT-058 的产出和计算成本；不能把粗覆盖或引导优化比例视为生成器命中率。
