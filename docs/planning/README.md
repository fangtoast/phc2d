---
title: 实验协议与决策记录
summary: 路由仍有效的长期计划，并冻结已完成、被取代或失去 planning 属性的历史记录。
page_type: landing
status: draft
audience: 研究用户、复现执行者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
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

各方向的总体目标、阶段顺序和当前进展：[正向预测](../forward/planning/README.md) · [逆向设计](../inverse/planning/README.md) · [数据建设](../data/planning/README.md) · [工程维护](../engineering/planning/README.md) · [物理验证](../physics/planning/README.md)。

五个方向的总计划分别记录推进阶段。下方保留实验原始协议和历史决策；最新项目状态见[项目地图](https://github.com/fangtoast/phc2d/blob/main/PROJECT_MAP.md)。

## 跨领域研究主线

| 阶段 | 工作 | 下一道检查 |
|---|---|---|
| 数据 | 建设晶胞和频谱数据，核查目标频段覆盖 | 数据分布及数值质量验收 |
| 正向 | 训练代理并评估冻结测试集 | 带对、k 点和带隙选择一致性 |
| 逆向 | 根据目标生成或优化候选晶胞 | 按实验协议筛选与冻结候选 |
| 物理验证 | 用 MPB 独立复算候选，按问题需要计算有限阵列 Meep 响应 | 带边采样、分辨率和目标覆盖 |
| 工程 | 维护接口、运行记录和复现环境 | 在各阶段核对合同与制品来源 |

当前决策和待完成的门槛以[项目地图](https://github.com/fangtoast/phc2d/blob/main/PROJECT_MAP.md)为准。

<a id="截稿前补充实验"></a>

## 正向补充实验与原始协议

- [单域全局局部消融协议](../../experiments/research/EXP-FWD-032-单域全局局部消融.md)规定 K5/F50 四域分支与容量对照。代理测试覆盖范围和训练限制见[分支消融结果](../results/forward/EXP-FWD-032-单域分支消融.md)。
- [四域多指标补充评价](../../experiments/research/EXP-FWD-031-多指标补充评价.md)：冻结已有测试身份，补算相对 L²、MAE、MSE/RMSE 与 P95；完整性与原 MRE 测试分开验收。

- [官方算子与通道融合对比](../../experiments/research/EXP-FWD-031-官方算子与通道融合对比.md)：四域三模型三种子，从零训练；先核查 12 项准入，训练与 validation 之外的评价另行安排。
- [同条件三seed收敛训练](../../experiments/research/EXP-FWD-026-收敛训练协议.md)：EXP-FWD-026/027在N40扩展，028在N56对齐六单域与三个seed；每平台最多8GPU，验证停止与1000轮上限。

- [三核心模型与分支消融固定预算确认](../../experiments/research/EXP-FWD-024-三核心模型固定预算确认.md)：2026-10-20授权；状态以run为准。
- [单孔形状迁移测试](../../experiments/research/EXP-DAT-007-单孔形状迁移测试.md)：六种代表孔形，先完成MPB数值pilot。
- PCSEL多晶格测试数据（EXP-DAT-008，协议入口见项目实验索引）：2026-10-21确认十二族各2000结构；授权M9生成及N40交付，保留generation-only边界。

## 仍可能约束后续工作的入口

两条逆向路线的阶段安排见[逆向总计划](../inverse/planning/README.md)。需要追查研究设计时，从[生成式专题](../inverse/planning/生成式逆向/README.md)或[物理反馈专题](../inverse/planning/鲁棒带隙逆向/研究总方案.md)进入。晶胞建设和验证由[数据总计划](../data/planning/README.md)衔接。

| 范围 | 入口 | 使用边界 |
|---|---|---|
| 研究阶段主线 | [FNO 与生成式网络研究计划](fno_generative_network_adjustment_plan_20260617.md) | 只约束其覆盖的任务族、gate 与 replay 边界；不自动覆盖后续 full-cell 任务 |
| Full-cell forward loss | [工作频率与带隙损失探索计划](工作频率与带隙损失探索计划.md) | 先通过加密 band-edge 标签门；固定 backbone，只比较一个新 loss 候选 |
| Full-cell forward 组件 | [FNO、TFNO 与 ConvNeXt 组件归因计划](../forward/planning/FNO-TFNO-ConvNeXt组件归因计划.md) | 固定原 loss；先做冻结诊断，再做同家族最小消融和跨家族桥接 |
| Full-cell inverse | [全胞逆向索引](全胞逆向索引.md) | 纯代理基线、MPB 代理适配与制造共同带隙研究；生成式协议和旧无梯度路线分别追溯 |
| Generative inverse | [INV-GEN-001](../inverse/planning/生成式逆向/README.md) | `EXP-INV-017+` 实验谱系，几何与 MPB 预检按对应实验协议执行 |
| 架构治理 | [项目代码结构重构](项目代码结构重构/README.md) | 作为待复核的长期架构记录；不能据此断言重构已完成 |
| PLN-ENG-001 仓库治理 | [仓库治理与维护](../engineering/planning/仓库治理与维护.md) | Git、数据、公共 API、CI 和文档的长期边界，含[源码迁移批次](../engineering/planning/架构调整与迁移计划.md) |
| 历史演进 | [时间线](时间线.md) | 用于查日期、取代关系和结果入口，不作为执行日志继续扩张 |

## 冻结区

按下表查询阶段记录。个别旧专题仍标为 active，是否继续实施以当前方向计划与对应证据为准。

| 冻结类别 | 入口 | 原因 |
|---|---|---|
| 已完成的 V2 / Field / A2 协议 | [早期研究索引](早期研究索引.md) | 已产生结果或准入结论，planning 属性已经结束 |
| 全胞数据与正向的阶段记录 | [全胞数据与正向计划](full_cell_forward_inverse_training/README.md) | 10k、50k、升级模型与 K=20 工作应从结果页核查 |
| 数据生成与数值验证的阶段记录 | [数据验证](数据验证/README.md) · [数据生成](数据生成/20260817%201w条数据高频截断k=20的情况下生成/B与G各1万条K20全胞Fourier数据生成计划.md) | 现有计划文字可能落后于运行证据 |
| 审计、调研、TODO 与验证构想 | [规划参考](reference/README.md) | 属于分析、参考或临时工作记忆，不是长期 planning |
| 被取代草案 | [历史计划索引](历史计划索引.md) | 仅用于追溯 |

## 后续写入规则

- 短任务 planning 默认不落盘。
- 只有研究阶段计划、架构调整、实验 campaign 和多任务 roadmap 可以长期保存。
- 已完成计划只补充结果链接和冻结状态，不在原计划中持续追加运行流水账。
- 新的方向决策写入所属领域的总体计划。跨方向工作由一处维护，其他方向链接过去。
