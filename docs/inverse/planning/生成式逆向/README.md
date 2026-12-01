---
title: 生成式逆向设计
summary: 按阅读目的查找研究主文、数据与模型方法、物理检验和阶段性证据。
page_type: landing
status: draft
audience: 首次了解项目的合作者、研究者与实验执行者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 3 minutes
primary_layer: L1
plan_state: active
effective_date: 2026-11-16
superseded_by: null
related_results: [EXP-INV-025, EXP-DAT-183]
---

<!--
  Reader entry for the generative inverse design research topic.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 生成式逆向设计

本专题研究一个设计问题：给定工作频率和两条相邻能带，怎样生成几种不同的二维晶胞，使它们的带隙都覆盖该频率？另一类请求只指定带对，比较在相同候选数内能找到多宽的相对带隙。首版固定正方晶格、两种材料和横电偏振。

**第一次了解这项工作，请读[《二维光子晶体的生成式逆向设计研究方案》](逆向设计研究方案.md)。** 文章从前人如何提出逆向问题写起，随后解释现有晶胞库缺少哪些训练实例、条件扩散怎样利用这些数据，以及如何判断模型真的学会了调频。想先看一个具体设计，可以阅读[覆盖 0.57 的两种晶胞](../../../planning/生成式逆向/按目标频率设计光子晶体.md)。

## 按问题深入阅读

| 读者想了解什么 | 主文 | 配套阅读 |
|---|---|---|
| 逆向设计能交付什么，怎样判定合格？ | [绪论](逆向设计研究方案.md#chapter-1) · [物理判据](逆向设计研究方案.md#chapter-2) | [研究范围与合同](研究合同.md) · [MPB 标签与带边复核](MPB协议审查.md) |
| 第一阶段为什么建设数据，如何补齐稀有目标？ | [晶胞数据集](逆向设计研究方案.md#chapter-4) | [九带对建设计划](../../../data/planning/九带对正带隙数据集建设计划.md) · [首版数据公开的条件](../../../data/planning/九带对数据论文补齐计划.md) |
| 从哪里提出新的晶胞形状？ | [数据与设计的关系](逆向设计研究方案.md#chapter-3) | [几何方法的文献依据](../../../planning/生成式逆向/几何文献调研.md) · [一次几何与目标采样的调整](../../../planning/生成式逆向/几何与目标采样.md) |
| 条件扩散怎样生成晶胞，物理引导在哪一步起作用？ | [条件扩散与物理引导](逆向设计研究方案.md#chapter-5) | [数据与模型实现细节](全谱主动学习与生成式逆向技术实施细节.md) · [组件接口](组件接口.md) · [采样时的物理引导](../../../planning/生成式逆向/物理引导生成式逆向总方案.md) |
| 哪些判断已有证据，下一项实验要区分什么？ | [阶段性结果与实验设计](逆向设计研究方案.md#chapter-6) · [预期贡献](逆向设计研究方案.md#chapter-7) | [对照实验矩阵](实验矩阵.md) · [研究决策与依据](../../../planning/生成式逆向/决策日志.md) · [数据选样复验](../../../results/data-provenance/EXP-DAT-183-多带对主动选样复验.md) · [连续频率生成试点](../../../results/inverse/EXP-INV-025-连续频率生成粗筛.md) |

## 实施与复现

当前阶段与下一项验收条件见[逆向设计研究规划](../README.md)。数据版本先核对[九带对建设计划](../../../data/planning/九带对正带隙数据集建设计划.md)，发布前另按[数据交付计划](../../../data/planning/九带对数据论文补齐计划.md)检查。早期组件交付及远程资源安排由[历史计划索引](../../../planning/历史计划索引.md)提供。下表给出可追查原始设置的实验协议。

| 实验问题 | 协议与已有结果 |
|---|---|
| 怎样提出参数化孔形并检验早期方案？ | [几何数据合同](../../../../experiments/research/EXP-DAT-009-参数化孔形与制造扰动.md) · [生成式逆向可行性协议](../../../../experiments/research/EXP-INV-017-生成式逆向物理可行性.md) |
| 多批采样能否为九个带对找到可行例？ | [两阶段多带对试验](../../../../experiments/research/EXP-INV-022-两阶段多带对扩散.md) · [远程续作协议](../../../../experiments/research/EXP-INV-023-远程多带对扩展.md) · [远程续作结果](../../../results/inverse/EXP-INV-023-远程多带对续作.md) |
| 额外物理计算如何介入？ | [物理引导生成对照](../../../../experiments/research/EXP-INV-024-物理引导生成模型比较.md) · [Meep 与 MPB 扩展协议](../../../../experiments/research/EXP-PHY-008-Meep-MPB验证.md) |
