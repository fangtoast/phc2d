---
title: 正向预测总体计划
summary: 从全谱基线进入网络重构，查找带隙目标、输出头、连续查询与场求解的实验顺序。
page_type: plan
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 2 minutes
primary_layer: L1
plan_state: active
effective_date: 2026-11-30
superseded_by: null
related_results:
  - docs/results/forward/EXP-FWD-032-单域分支消融.md
  - docs/results/forward/EXP-FWD-034-指定带边损失试点.md
  - docs/results/forward/EXP-FWD-035-等量补样对照.md
  - docs/results/forward/EXP-FWD-036-跨池带边校准.md
  - docs/results/data-provenance/EXP-DAT-200-带边代理回顾对照.md
---

<!--
  先建立可信的同域基线，再比较组件贡献与跨域泛化。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 正向预测总体计划

**后续网络改动按[正向模型重构计划](正向模型重构计划.md)推进。** 第一轮固定 Global–Local 骨干和 K5 波矢网格，分开检验损失与输出头对漏判、误报和整谱精度的影响。下一步按误差来源选择空间查询、迁移训练与物理求解验证。

[当前任务](正向模型重构计划.md#current) · [损失函数](正向模型重构计划.md#loss) · [输出头](正向模型重构计划.md#heads) · [四组对照](正向模型重构计划.md#factorial) · [前期错误诊断](面向逆向设计的正向代理.md) · [专题文献与 BibTeX](文献/README.md)

| 阶段 | 主要工作 | 当前进展 |
|---|---|---|
| 建立同域基线 | 固定数据划分、训练预算和评估指标 | 已有[七种训练制度的十二域评估](../../results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md) |
| 区分模型组件的贡献 | 在同家族中比较完整网络、单支和容量对照 | [单域分支消融](../../results/forward/EXP-FWD-032-单域分支消融.md)已形成测试结果 |
| 验证混合训练与迁移 | 检查冻结测试集及独立来源上的收益是否一致 | 等量混合分支的模型排序仍取决于完整测试和联合审计 |
| 为逆向设计调整正向模型 | 以组件干预与粗密波矢分解确定监督目标 | [v51 读出小试](../../results/forward/EXP-FWD-039-v51读出层适配.md) · [受限更新](../../results/forward/EXP-FWD-039-局部与读出微调.md) · [v51 粗密带边](../../results/forward/EXP-FWD-037-v51频谱与带边口径.md) |

原有组件归因继续核对等量混合分支的测试覆盖与模型来源。[混合分支协议](../../../experiments/research/EXP-FWD-033-等量混合分支消融.md) · [组件归因专题](FNO-TFNO-ConvNeXt组件归因计划.md)
