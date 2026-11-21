---
title: EXP-DAT-069 B5 与 B6 已验证母体引导
summary: 比较从已验证带隙母体出发的目标引导与随机场起点。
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
related_results: [EXP-DAT-058, EXP-DAT-067]
---

# EXP-DAT-069 B5 与 B6 已验证母体引导

EXP-DAT-067 中随机场起点的目标粗覆盖较低。对 B5 / 0.64、0.66 和 B6 / 0.67、0.70，分别从已验证开发集选16条不同记录母系：8条已有可靠目标覆盖，8条带隙与目标差距小于0.03但不覆盖。按固定种子和带边记录选母体，再用相同 PWE 设置生成后代。[配置](../../configs/research/exp_dat_069_b5_b6_verified_mothers.yaml)

保留每个后代的真实来源母系，任何与母体或其他参考在周期对齐后相差不超过40像素的后代均隔离。对其余后代进行81点 MPB 和命中者密集复核，分别报告覆盖母体保持率、未覆盖母体转为覆盖的比例及新增不同晶胞数。此方法增加可训练的结构变化，不能把同一母系后代算成新的独立母系；与 EXP-DAT-067 的不同起点是探索性比较。
