---
title: 正向预测总体计划
summary: 从全谱基线和组件归因，进入逆向任务所需的带边预测和快速选样。
page_type: plan
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-02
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

当前要改的是正向代理的训练目标和内部组件。以强全谱 Global–Local 为起点，对比真实带边波矢监督、局部支路及读出层更新，在 v51 同几何的粗谱与精化标签上检验目标频率误判和原域遗忘。[模型诊断与调整顺序](面向逆向设计的正向代理.md) · [专题文献与 BibTeX](文献/README.md)

| 阶段 | 主要工作 | 当前进展 |
|---|---|---|
| 建立同域基线 | 固定数据划分、训练预算和评估指标 | 已有[七种训练制度的十二域评估](../../results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md) |
| 区分模型组件的贡献 | 在同家族中比较完整网络、单支和容量对照 | [单域分支消融](../../results/forward/EXP-FWD-032-单域分支消融.md)已形成测试结果 |
| 验证混合训练与迁移 | 检查冻结测试集及独立来源上的收益是否一致 | 等量混合分支的模型排序仍取决于完整测试和联合审计 |
| 为逆向设计调整正向模型 | 以组件干预与粗密波矢分解确定监督目标 | [v51 读出小试](../../results/forward/EXP-FWD-039-v51读出层适配.md) · [受限更新](../../results/forward/EXP-FWD-039-局部与读出微调.md) · [v51 粗密带边](../../results/forward/EXP-FWD-037-v51频谱与带边口径.md) |

原有组件归因继续核对等量混合分支的测试覆盖与模型来源。[混合分支协议](../../../experiments/research/EXP-FWD-033-等量混合分支消融.md) · [组件归因专题](FNO-TFNO-ConvNeXt组件归因计划.md)
