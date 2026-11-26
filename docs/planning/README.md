---
title: 实验协议与决策记录
summary: 路由仍有效的长期计划，并冻结已完成、被取代或失去 planning 属性的历史记录。
page_type: landing
status: draft
audience: 研究用户、复现执行者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-23
reading_time: 4 minutes
primary_layer: L4
---

<!--
  Transitional planning and protocol index for phc2d.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 实验协议与决策记录

`planning/` 是过渡中的协议与历史决策库，不是当前状态页。计划不能证明实验完成；先看[项目地图](https://github.com/fangtoast/phc2d/blob/main/PROJECT_MAP.md)和[当前结果](../结果/README.md)，再回到这里核查实验原本如何设计。

## 截稿前补充实验

- [三核心模型与分支消融固定预算确认](https://github.com/fangtoast/phc2d/blob/main/experiments/research/EXP-FWD-024-%E4%B8%89%E6%A0%B8%E5%BF%83%E6%A8%A1%E5%9E%8B%E5%9B%BA%E5%AE%9A%E9%A2%84%E7%AE%97%E7%A1%AE%E8%AE%A4.md)：2026-10-20授权；状态以run为准。
- [单孔形状迁移测试](https://github.com/fangtoast/phc2d/blob/main/experiments/research/EXP-DAT-007-%E5%8D%95%E5%AD%94%E5%BD%A2%E7%8A%B6%E8%BF%81%E7%A7%BB%E6%B5%8B%E8%AF%95.md)：六种代表孔形，先完成MPB数值pilot。

## 截稿前补充实验

- [单域全局局部消融](../../experiments/research/EXP-FWD-032-单域全局局部消融.md)：K5/F50 四域分支与容量对照；待完成基线审计、执行清单和准入。
- [四域多指标补充评价](../../experiments/research/EXP-FWD-031-多指标补充评价.md)：冻结已有测试身份，补算相对 L²、MAE、MSE/RMSE 与 P95；完整性与原 MRE 测试分开验收。

- [官方算子与通道融合对比](../../experiments/research/EXP-FWD-031-官方算子与通道融合对比.md)：四域三模型三种子，从零训练；先核查 12 项准入，训练与 validation 之外的评价另行安排。
- [同条件三seed收敛训练](../../experiments/research/EXP-FWD-026-收敛训练协议.md)：EXP-FWD-026/027在N40扩展，028在N56对齐六单域与三个seed；每平台最多8GPU，验证停止与1000轮上限。

- [三核心模型与分支消融固定预算确认](../../experiments/research/EXP-FWD-024-三核心模型固定预算确认.md)：2026-10-20授权；状态以run为准。
- [单孔形状迁移测试](../../experiments/research/EXP-DAT-007-单孔形状迁移测试.md)：六种代表孔形，先完成MPB数值pilot。
- PCSEL多晶格测试数据（EXP-DAT-008，协议入口见项目实验索引）：2026-10-21确认十二族各2000结构；授权M9生成及N40交付，保留generation-only边界。

## 仍可能约束后续工作的入口

生成式逆向的最终目标是用同一个模型覆盖前 10 条 TE 能带的九个相邻带对，在可行区域内连续调频。少数带对用于阶段验证。指定频率时，按带隙是否包含目标频率计算生成器筛选前的命中率。只指定带对时，按经 MPB 验证的最大相对带宽择优。[INV-GEN-001 研究入口](生成式逆向/README.md)

从全部旧划分选择正带隙晶胞，建立独立的新逆向训练与评测域。拟为九个主带对各交付 1,000 个物理复核晶胞；存量清单、几何示意、补样和配额验收见[九带对正带隙数据集建设计划](生成式逆向/九带对正带隙数据集建设计划.md)。生成需求与验收见[全谱主动学习与生成式逆向设计路线](生成式逆向/全谱主动学习与生成式逆向设计路线.md)，既有 PWE 与 MPB 方案见[物理引导总方案](生成式逆向/物理引导生成式逆向总方案.md)。

非生成式逆向研究从给定晶胞出发，先用冻结的正向模型提出几何修改，再检验少量 MPB 观测能否改善优化效果与扰动后的共同带隙。[可微代理与物理反馈总方案](鲁棒带隙逆向/研究总方案.md)解释方法选择，[推进与交付](鲁棒带隙逆向/推进与交付.md)组织工作包。来源 8 的梯度验证与后续五个独立来源的试验已有结果。[来源 8 梯度检验](../results/inverse/EXP-INV-012-来源8梯度与物理复核.md) · [独立来源复核](../results/inverse/EXP-INV-016-独立来源与物理反馈结果.md)

| 范围 | 入口 | 使用边界 |
|---|---|---|
| 研究阶段主线 | [FNO 与生成式网络研究计划](fno_generative_network_adjustment_plan_20260617.md) | 只约束其覆盖的任务族、gate 与 replay 边界；不自动覆盖后续 full-cell 任务 |
| Full-cell forward loss | [工作频率与带隙损失探索计划](工作频率与带隙损失探索计划.md) | 先通过加密 band-edge 标签门；固定 backbone，只比较一个新 loss 候选 |
| Full-cell forward 组件 | [FNO、TFNO 与 ConvNeXt 组件归因计划](FNO-TFNO-ConvNeXt组件归因计划.md) | 固定原 loss；先做冻结诊断，再做同家族最小消融和跨家族桥接 |
| Full-cell inverse | [全胞逆向索引](全胞逆向索引.md) | 纯代理基线、MPB 代理适配与制造共同带隙研究；生成式协议和旧无梯度路线分别追溯 |
| Generative inverse | [INV-GEN-001](生成式逆向/README.md) | `EXP-INV-017+` 实验谱系，几何与 MPB 预检按对应实验协议执行 |
| 架构治理 | [项目代码结构重构](项目代码结构重构/README.md) | 作为待复核的长期架构记录；不能据此断言重构已完成 |
| 仓库治理 | [仓库治理与维护](仓库治理与维护.md) | Git、数据、公共 API、CI 和文档的长期边界与阶段 gate |
| 历史演进 | [时间线](时间线.md) | 用于查日期、取代关系和结果入口，不作为执行日志继续扩张 |

## 冻结区

以下内容保留原路径，但不再作为默认执行入口，也不逐篇重写：

| 冻结类别 | 入口 | 原因 |
|---|---|---|
| 已完成的 V2 / Field / A2 协议 | [早期研究索引](早期研究索引.md) | 已产生结果或准入结论，planning 属性已经结束 |
| 已完成的全胞数据与正向计划 | [全胞数据与正向计划](full_cell_forward_inverse_training/README.md) | 10k、50k、升级模型与 K=20 工作应从结果页核查 |
| 已完成的数据生成与数值验证计划 | [数据验证](数据验证/README.md) · [数据生成](数据生成/20260817%201w条数据高频截断k=20的情况下生成/B与G各1万条K20全胞Fourier数据生成计划.md) | 现有计划文字可能落后于运行证据 |
| 审计、调研、TODO 与验证构想 | [规划参考](reference/README.md) | 属于分析、参考或临时工作记忆，不是长期 planning |
| 被取代草案 | [历史计划索引](历史计划索引.md) | 仅用于追溯 |

## 后续写入规则

- 短任务 planning 默认不落盘。
- 只有研究阶段计划、架构调整、实验 campaign 和多任务 roadmap 可以长期保存。
- 已完成计划只补充结果链接和冻结状态，不在原计划中持续追加运行流水账。
- 新研究决策未来进入 `docs/决策/`；本轮不创建空目录，也不搬迁历史文件。
