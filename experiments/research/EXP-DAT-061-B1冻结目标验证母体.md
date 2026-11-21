---
title: EXP-DAT-061 B1 冻结目标验证母体
summary: 为B1 / 0.29补充先固定母系的验证候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-053, EXP-DAT-059]
---

# EXP-DAT-061 B1 冻结目标验证母体

当前冻结混合集的 B1–B2 验证侧只有8个稳定正带隙结构，且新增随机场批次对0.29没有可靠覆盖。先创建512个新验证母体并固定掩膜和谱系，再使用固定 PWE 参数生成 B1 / 0.29 二值后代；对母体和后代与已知参考及批内对象作40像素周期对齐近重复筛查。[配置](../../configs/research/exp_dat_061_b1_frozen_guidance.yaml)

对筛查通过的后代统一执行81点全 BZ 十带 MPB；按冻结顺序最多取20个粗覆盖0.29的候选进行密集波矢与空间分辨率复核。只将稳定正带隙和数值误差收紧后可靠覆盖的结构计入各自数量；母系跨划分与近重复候选不得入库。该批仅补充验证侧，不用作训练或测试；0.29是阶段锚点，不是频率支持范围的限制。
