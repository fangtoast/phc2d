---
title: INV-GEN-001 生成式逆向研究入口
summary: 同一生成模型面向九个相邻带对的目标频率覆盖与最大相对带宽任务，以及筛选前的验收口径。
page_type: landing
status: draft
audience: 研究负责人、开发者与实验执行者
owner: fangtoast
last_reviewed: 2026-11-21
reading_time: 4 minutes
primary_layer: L1
plan_state: active
effective_date: 2026-11-16
superseded_by: null
related_results: []
---

<!--
  INV-GEN-001 generative inverse-design research entry.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# INV-GEN-001 生成式逆向研究入口

目标是用同一个模型从头生成二维光子晶体晶胞。固定正方晶格、TE 偏振和两种材料，晶胞形状可自由变化，包括不规则形状和跨晶胞边界连通的周期结构。

## 两类设计需求

| 用户输入 | 合格结构与评价方式 |
|---|---|
| 指定带对，要求带隙包含目标频率 | 目标频率严格落在指定带对的 MPB 上下带边之间即算命中。例如对 0.57，带隙 0.56–0.66 和 0.55–0.59 都满足要求。 |
| 只指定带对，要求最大相对带宽 | 在指定带对形成正带隙的候选中，按带宽除以带隙中心频率择优，报告固定生成预算内经 MPB 验证的最佳值。 |

频率任务的主要验收指标是**生成器筛选前的命中率**。关闭外部物理引导，对整批原始二值候选逐个用 MPB 判定，以命中数除以该批生成总数。比较相同噪声和候选数下切换带对或频率后的命中率。代理筛选及物理引导对最终交付的收益另行报告。

少数已知可行带对用于阶段验证。最终要由同一模型检查点覆盖前 10 条 TE 能带的九个相邻带对，支持在各带对的可行区域内连续调频。测试包含训练时留出的频率，切换目标无需重新训练。模型、数据和采样方法留待实施讨论。

## 阅读顺序

新逆向数据集从旧训练、验证和测试结构中按谱系重新划分。首轮建议 B3–B4 扩展母结构，B7–B8 / 0.57 先复核已有晶胞，B4–B5 用于调频对照。[正带隙库与连续频率覆盖表](全谱主动学习与生成式逆向技术实施细节.md#positive-gap-inventory) · [首轮频率与建议数量](全谱主动学习与生成式逆向技术实施细节.md#round-one-domain)

| 问题 | 页面 |
|---|---|
| 研究合同与范围 | [研究合同](研究合同.md) |
| 组件如何连接 | [组件接口](组件接口.md) |
| 几何文献与候选族 | [C01 几何文献调研](几何文献调研.md) |
| MPB 标签与 k 点 | [C03 MPB 协议审查](MPB协议审查.md) |
| 先做什么 | [推进与交付](推进与交付.md) |
| 实验如何比较 | [实验矩阵](实验矩阵.md) |
| 决策如何记录 | [决策日志](决策日志.md) |
| 正式实验草案 | [EXP-INV-017](../../../experiments/research/EXP-INV-017-生成式逆向物理可行性.md) |
| 九个相邻带对的两阶段实验 | [EXP-INV-022](../../../experiments/research/EXP-INV-022-两阶段多带对扩散.md) |
| 远程续作与资源分工 | [远程执行方案](远程执行方案.md) · [EXP-INV-023](../../../experiments/research/EXP-INV-023-远程多带对扩展.md) |
| EXP-INV-023 当前结果 | [远程多带对续作](../../../docs/results/inverse/EXP-INV-023-远程多带对续作.md) |
| 物理引导总方案 | [物理引导生成式逆向设计总方案](物理引导生成式逆向总方案.md) |
| 全谱数据与主动学习路线 | [全谱主动学习与生成式逆向设计路线](全谱主动学习与生成式逆向设计路线.md) |
| 现有多少晶胞、怎样补齐九个带对 | [九带对正带隙数据集建设计划](九带对正带隙数据集建设计划.md) |
| 技术实施细节 | [全谱主动学习与生成式逆向技术实施细节](全谱主动学习与生成式逆向技术实施细节.md) |
| 新数据合同 | [EXP-DAT-009](../../../experiments/research/EXP-DAT-009-参数化孔形与制造扰动.md) |
| 新模型比较 | [EXP-INV-024](../../../experiments/research/EXP-INV-024-物理引导生成模型比较.md) |
| Meep 与 MPB 验证 | [EXP-PHY-008](../../../experiments/research/EXP-PHY-008-Meep-MPB验证.md) |

## 证据边界

历史 `generative_inverse.md`、cVAE 和 diffusion 配置只证明既有协议或配置，不证明本研究线已完成训练或物理成功。当前生成式研究的正式证据从 `EXP-INV-017` 起登记，运行产物进入 `runs/`，结论进入 `docs/results/inverse/`。

- [几何与目标采样调整](几何与目标采样.md)：基于现有标签与物理扫描调整参数空间和条件采样。
