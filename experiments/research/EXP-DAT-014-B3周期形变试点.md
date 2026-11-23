---
title: EXP-DAT-014 B3周期形变试点
summary: 对已计算的B3母体偏移结构增加周期位移，探索目标频率。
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
related_results: [EXP-DAT-011]
---

# EXP-DAT-014 B3周期形变试点

对EXP-DAT-011已计算的母体偏移晶胞施加1和2像素幅度的平滑周期位移。排除用于EXP-DAT-013验证集的母体，并排除与原候选或新候选存在周期平移和正方对称等价的晶胞。固定28个候选，保存母体源行、前次候选、位移幅度、相位、随机种子与哈希。

全部候选先计算 r64、9×9 BZ十条TE能带，对B3–B4的0.46和0.49分别计算覆盖。粗标命中仅供确定后续密采样候选。保存全部未命中和失败的频谱及资源成本。配置见[exp_dat_014_b3_warp.yaml](../../configs/research/exp_dat_014_b3_warp.yaml)，原始结果保存在 `runs/{yyyymmdd}/EXP-DAT-014_时间戳/`。
