---
title: EXP-DAT-011 B3晶胞提案试点
summary: 比较周期母体偏移和独立周期场的B3粗标命中。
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
related_results: []
---

# EXP-DAT-011 B3晶胞提案试点

从冻结候选母体中选择16个不同晶胞，按目标频率0.46及0.49分别从接近的带边选8个，使用周期材料边界偏移产生变体。另外以独立随机种子生成16个周期场晶胞。两组均计算 r64、9×9 BZ的十条TE能带，并对0.46与0.49分别统计正带隙覆盖和不同母结构数。候选及原始谱全部保存，几何哈希、母体和变换写入manifest。首批为开发探索，粗标命中及全BZ加密复核分别报告。

使用[冻结配置](../../configs/research/exp_dat_011_b3_pilot.yaml)，原始输出进入 `runs/{yyyymmdd}/EXP-DAT-011_时间戳/`。32候选不是对全部形貌族成功率的估计，正式配额根据密采样和实际计算成本逐轮扩充。
