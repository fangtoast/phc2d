---
title: EXP-DAT-059 B7 冻结目标评估母体
summary: 为B7 / 0.57构造先固定母系的验证与测试候选。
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
related_results: [EXP-DAT-052, EXP-DAT-053, EXP-DAT-056]
---

# EXP-DAT-059 B7 冻结目标评估母体

现有独立随机场测试结构中 B7–B8 / 0.57 无可靠目标覆盖。借鉴 EXP-DAT-052 的冻结流程，先创建验证、测试各256个新周期场母体并锁定掩膜与划分，再使用 EXP-DAT-056 的固定 PWE 参数独立生成 B7 / 0.57 后代；母体与后代均按40像素周期对齐阈值对已知参考和批内对象做近重复筛查，隔离交叉匹配。[配置](../../configs/research/exp_dat_059_b7_frozen_guidance.yaml)

对合格后代统一执行81点全 BZ 十带 MPB，每个划分按冻结顺序最多取12个粗覆盖0.57的候选进行密集波矢与分辨率复核；记录稳定带隙与可靠频率覆盖，缺额不能复制凑数。测试母系不用于训练、模型选参或策略调整；该批是独立评估数据构建，不是生成器表现。其目标频率是阶段重点，不代表支持范围仅限0.57。
