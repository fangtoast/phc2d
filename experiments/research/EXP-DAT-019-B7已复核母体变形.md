---
title: EXP-DAT-019 B7已复核母体变形
summary: 围绕一个B7目标命中母体和三个近目标母体生成新周期几何。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-010]
---

# EXP-DAT-019 B7已复核母体变形

EXP-DAT-010的候选3在密采样下覆盖0.57，候选2、19、20的数值收敛带隙紧邻该频率。围绕四个母体各产生8个周期偏移或周期位移晶胞，排除EXP-DAT-017候选的周期等价几何。生成参数、母体物理复核哈希和所有实际掩膜记录在运行输入中。

32个候选先计算r64、9×9 BZ十带，粗标命中0.57后依照已冻结的密采样协议复核。此批构成四条母体的开发变体，记录不同几何与母体数。配置见[exp_dat_019_b7_validated_neighbors.yaml](../../configs/research/exp_dat_019_b7_validated_neighbors.yaml)。
