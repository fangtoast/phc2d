---
title: phc2d 文档
summary: 从晶胞、能带与带隙的关系理解正向预测、逆向设计，以及两者共用的数据和物理检验。
page_type: landing
status: draft
audience: 研究使用者、研究生、开发者与评审者
owner: 研究生维护，导师审阅研究主张
last_reviewed: 2026-11-23
reading_time: 5 minutes
primary_layer: L4
---

<!--
  Five-minute reader entrypoint for phc2d.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# phc2d 文档

二维光子晶体由一个材料单元周期重复而成，这个单元称为晶胞。材料如何排列，决定了光在哪些频率可以传播。正向研究从一幅晶胞图出发，希望快速预测它的能带。逆向研究从所需的光学性质出发，例如指定两条相邻能带和希望带隙覆盖的频率，寻找可行的材料排布。这两个问题共用晶胞与频谱数据，各有自己的检验方法。

> **证据边界：** 计划、代码实现、smoke、surrogate 指标、solver replay 与物理验证是不同层级。文档存在不等于实验完成，当前任务优先级以[项目地图](https://github.com/fangtoast/phc2d/blob/main/PROJECT_MAP.md)为准。

## 正向预测与逆向设计

**已知晶胞，预测能带。** 对大量形状逐个求解麦克斯韦方程需要反复计算。正向研究利用已有的晶胞和频谱训练代理模型，希望更快地得到整张能带图，或回答指定波矢处的频率。实验需要区分架构本身与模型规模各带来了多少收益。[正向与查询方法](方法/正向与查询代理.md) · [模型容量对照](results/forward/EXP-FWD-032-单域分支消融.md)

**已知工作频率，生成晶胞。** 同一个带隙要求可能对应多种材料排布。生成式逆向先补充稀有目标的晶胞实例，再训练模型按给定带对和频率提出多种形状。改变输入频率后，能否得到更符合新要求的设计，是这条路线要回答的问题。[生成式逆向研究方案](planning/生成式逆向/逆向设计研究方案.md) · [连续频率生成试点](results/inverse/EXP-INV-025-连续频率生成粗筛.md)

**已有初始晶胞，优化形状。** 另一条逆向路线从给定结构出发，用代理模型估计怎样移动材料边界，再用物理计算检验修改后的带隙。这条路线尤其关心，预测能带准确的模型，能否也给出可靠的调整方向。[可微代理与物理反馈方案](planning/鲁棒带隙逆向/研究总方案.md) · [独立来源试验](results/inverse/EXP-INV-016-独立来源与物理反馈结果.md)

## 数据从哪里来，设计怎样检验

计算一个晶胞，可以得到多条能带，因而同一份数据可用于预测、选样和逆向设计。遇到例子稀少的频段，主动学习帮助选择下一批值得计算的结构。对于最终提交的晶胞，项目用能带求解器 MPB 独立复算，检查加密采样后目标频率是否仍在带隙内。[全胞数据生成](方法/全胞双路线.md) · [主动选样复验](results/data-provenance/EXP-DAT-183-多带对主动选样复验.md) · [带边校准实例](results/inverse/EXP-INV-022-带边采样校准.md)

项目还研究给定晶胞和波矢时电磁场如何分布，以及有限阵列在外部激励下如何散射。两项问题分别有场预测和时域计算的证据。[本征场与物理约束](方法/本征场与PINO.md) · [有限阵列与散射](概念/Meep有限阵列与散射.md)

每项试验的结果页说明基线、计算条件和观测，并可回查求解器输出。正在推进的任务集中记录在项目地图。[当前结果](结果/README.md) · [实验与证据库](results/README.md) · [项目地图](https://github.com/fangtoast/phc2d/blob/main/PROJECT_MAP.md)

## 推荐阅读顺序

| 顺序 | 入口 | 读完后应知道什么 |
|---|---|---|
| 1. Overview | 本页 | 项目对象、研究闭环与证据层级 |
| 2. Current State | [项目地图](https://github.com/fangtoast/phc2d/blob/main/PROJECT_MAP.md) | 当前主线、阻塞项和下一道研究 gate |
| 3. Results | [当前结果](结果/README.md) | 主要实验、当前结论、状态与 Experiment ID |
| 4. Evidence | [实验与证据库](results/README.md) | 数据身份、指标、run、solver 与原始制品入口 |

## 去哪里继续阅读

| 需要 | 入口 | 唯一职责 |
|---|---|---|
| 第一次运行 | [开始](开始/README.md) | 最短可执行路径与环境边界 |
| 理解研究概念 | [概念](概念/README.md) | 物理对象、数据语义与研究闭环 |
| 理解方法 | [方法](方法/README.md) | 输入输出、公式、shape、模型与局限 |
| 讨论或撰写研究方案 | [研究方案与协作方法](collaboration.md#research-method) | 从研究问题、文献依据和待检验的判断组织主文 |
| 查看实验协议 | [实验协议与决策记录](planning/README.md) | 长期计划、正式协议和历史决策 |
| 执行具体任务 | [指南](指南/README.md) | 可重复操作步骤与停止条件 |
| 查询精确定义 | [参考](参考/README.md) | CLI、schema、模型身份、公式与运行合同 |
| 追溯旧材料 | [历史档案](历史档案.md) | 被取代计划、旧报告、preflight 与 smoke |

AI 新建或实质改写的页面默认是 Draft。只有人类负责人明确审阅后，才可标为 Reviewed 或 Canonical。
