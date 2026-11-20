---
title: INV-GEN-001 生成式逆向研究入口
summary: 面向可配置带隙目标的生成式二维光子晶体逆向研究合同、接口和阶段门。
page_type: landing
status: draft
audience: 研究负责人、开发者与实验执行者
owner: fangtoast
last_reviewed: 2026-11-17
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

本研究线面向二维周期光子晶体的可配置带隙目标，采用条件生成模型产生多个结构候选，再由代理筛选和真实 MPB 完整 BZ 计算完成物理验收。研究线复用现有 `phc2d` 数据、代理、候选和 replay 接口，与 `EXP-INV-012–016` 的可微代理与 MPB 反馈路线并列维护。

## 当前边界

- 物理底座暂固定为正方晶格、64×64 学习表示、二值材料、TE 主线和 MPB 周期本征频率求解。
- 目标由 `TargetSpec` 与 target manifest 配置，支持最大完整带隙、指定带间隙、指定目标频率和多目标任务。
- B4–B5 与 0.57 只作为 Pilot manifest 的示例条件，不是全项目常量。
- 第一阶段只推进小规模几何和物理可行性验证，正式数据集和大规模训练须经过阶段门。

## 阅读顺序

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
| 技术实施细节 | [全谱主动学习与生成式逆向技术实施细节](全谱主动学习与生成式逆向技术实施细节.md) |
| 新数据合同 | [EXP-DAT-009](../../../experiments/research/EXP-DAT-009-参数化孔形与制造扰动.md) |
| 新模型比较 | [EXP-INV-024](../../../experiments/research/EXP-INV-024-物理引导生成模型比较.md) |
| Meep 与 MPB 验证 | [EXP-PHY-008](../../../experiments/research/EXP-PHY-008-Meep-MPB验证.md) |

## 证据边界

历史 `generative_inverse.md`、cVAE 和 diffusion 配置只证明既有协议或配置，不证明本研究线已完成训练或物理成功。当前生成式研究的正式证据从 `EXP-INV-017` 起登记，运行产物进入 `runs/`，结论进入 `docs/results/inverse/`。

- [几何与目标采样调整](几何与目标采样.md)：基于现有标签与物理扫描调整参数空间和条件采样。
