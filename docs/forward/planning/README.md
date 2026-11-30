---
title: 正向预测总体计划
summary: 先建立可信的同域基线，再比较组件贡献与跨域泛化。
page_type: plan
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L1
plan_state: active
effective_date: 2026-11-30
superseded_by: null
related_results: [docs/results/forward/EXP-FWD-032-单域分支消融.md]
---

<!--
  先建立可信的同域基线，再比较组件贡献与跨域泛化。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 正向预测总体计划

目标是判断哪些模型能可靠地预测完整能带，以及这种能力在哪些晶胞分布上成立。

| 阶段 | 主要工作 | 当前进展 |
|---|---|---|
| 建立同域基线 | 固定数据划分、训练预算和评估指标 | 已有[七种训练制度的十二域评估](../../results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md) |
| 区分模型组件的贡献 | 在同家族中比较完整网络、单支和容量对照 | [单域分支消融](../../results/forward/EXP-FWD-032-单域分支消融.md)已形成测试结果 |
| 验证混合训练与迁移 | 检查冻结测试集及独立来源上的收益是否一致 | 等量混合分支的模型排序仍取决于完整测试和联合审计 |

当前工作是核对等量混合分支试验的测试覆盖与模型来源，再决定是否更新比较。[混合分支协议](../../../experiments/research/EXP-FWD-033-等量混合分支消融.md) · [组件归因专题](FNO-TFNO-ConvNeXt组件归因计划.md)
