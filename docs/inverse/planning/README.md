---
title: 逆向研究规划
summary: 按实验阶段核对生成与优化两条路线，保留连续调频及独立来源覆盖的待解决问题。
page_type: plan
status: draft
audience: 光子晶体研究者与实验复现者
owner: 研究生维护，导师审阅科学判断
last_reviewed: 2026-11-30
reading_time: 3 minutes
primary_layer: L1
plan_state: active
effective_date: 2026-11-30
superseded_by: null
related_results:
  - docs/inverse/results.md
  - docs/results/inverse/EXP-INV-016-独立来源与物理反馈结果.md
  - docs/results/inverse/EXP-INV-022-单模型九带对验证.md
  - docs/results/inverse/EXP-INV-026-扩充开发数据对照.md
---

<!--
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 逆向研究规划

目标是给定带隙要求，找到经独立能带计算确认的晶胞。两条路线分别从目标频率和已有晶胞出发。

| 路线 | 第一阶段 | 第二阶段 | 第三阶段 |
|---|---|---|---|
| 从目标频率生成晶胞 | 建设覆盖九个相邻带对的晶胞与能带数据集 | 在已有可行解的频段训练条件生成模型，检验调频能力 | 扩展到更多可行频段，报告不同目标的命中率和设计多样性 |
| 从已有晶胞优化形状 | 用纯代理建立优化基线 | 引入少量 MPB 反馈，比较优化终点 | 在独立初始结构与制造扰动下验收带隙和计算成本 |

**当前进展。** 生成路线已在九个指定目标找到可行候选，整批输出随频率切换的收益仍不稳定。形状优化已完成五个独立来源的对照，受测终点均未覆盖目标。[生成式研究方案](../../planning/生成式逆向/逆向设计研究方案.md) · [已有晶胞优化方案](../../planning/鲁棒带隙逆向/研究总方案.md) · [结果与证据](../results.md)

## 已完成的阶段

- [x] **回放代理设计的终点。** 在 Test625 上取得完整能带回放误差，随后把评价转向目标带隙。五个独立来源的比较中，局部带边误差降低，优化终点仍未覆盖目标。[Test625 回放](../../结果/EXP-INV-004-Objective-Bridge.md) · [独立来源对照](../../results/inverse/EXP-INV-016-独立来源与物理反馈结果.md)
- [x] **寻找各带对的可行晶胞。** 同一检查点分多批为九个指定目标各找到至少一个通过 MPB 的候选。固定预算批次未达九个目标全部通过。[带对、带边和预算](../../results/inverse/EXP-INV-022-单模型九带对验证.md)
- [x] **测量整批输出的命中。** 四个条件、三个匹配训练种子分别直接生成晶胞。补入 626 个开发晶胞后，已确认命中数有增有减。[原始输出](../../results/inverse/EXP-INV-025-连续频率生成粗筛.md) · [扩充对照](../../results/inverse/EXP-INV-026-扩充开发数据对照.md)

## 待解决的问题

- [ ] **连续调频。** 研究执行者按[实验矩阵](../../planning/生成式逆向/实验矩阵.md)比较冻结的新批次。在可行频段内固定噪声、切换目标，以全部原始输出为分母，检验覆盖新目标的收益能否跨训练种子重复。若粗筛阴性只做抽查，单列已确认命中下界。
- [ ] **已有晶胞的目标可达性。** 项目负责人先根据[独立来源对照](../../results/inverse/EXP-INV-016-独立来源与物理反馈结果.md)审阅目标和几何参数范围，确定是否进入新一轮设计。研究执行者再按冻结的目标、来源和物理预算比较名义及扰动后的终点。

[方法与指标](../methods/README.md) · [主要结果](../results.md) · [全部实验证据](../evidence/README.md)
