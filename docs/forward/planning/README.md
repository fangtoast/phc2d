---
title: 正向预测总体计划
summary: 从全谱基线和组件归因，进入逆向任务所需的带边预测和快速选样。
page_type: plan
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-01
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

目前要解决的是给定带对和频率，能否用 Global–Local 快速筛出经 MPB 确认的晶胞。已有全谱基准用来约束精度回退，主动选样则按同一预算下的命中与耗时决定是否替换 ConvNeXt。[面向逆向设计的正向代理](面向逆向设计的正向代理.md) · [专题文献与 BibTeX](文献/README.md)

| 阶段 | 主要工作 | 当前进展 |
|---|---|---|
| 建立同域基线 | 固定数据划分、训练预算和评估指标 | 已有[七种训练制度的十二域评估](../../results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md) |
| 区分模型组件的贡献 | 在同家族中比较完整网络、单支和容量对照 | [单域分支消融](../../results/forward/EXP-FWD-032-单域分支消融.md)已形成测试结果 |
| 验证混合训练与迁移 | 检查冻结测试集及独立来源上的收益是否一致 | 等量混合分支的模型排序仍取决于完整测试和联合审计 |
| 为逆向设计筛选候选 | 以同名额检验指定带边、候选排序、密核确认和速度 | 已完成[三种子等量补样](../../results/forward/EXP-FWD-035-等量补样对照.md)及[冻结带边跨池校准](../../results/forward/EXP-FWD-036-跨池带边校准.md)，下一步在新母系上前瞻比较 |

原有组件归因继续核对等量混合分支的测试覆盖与模型来源。[混合分支协议](../../../experiments/research/EXP-FWD-033-等量混合分支消融.md) · [组件归因专题](FNO-TFNO-ConvNeXt组件归因计划.md)
