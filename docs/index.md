---
title: phc2d 文档
summary: 从正向阶段结果进入逆向数据生成、主动学习与生成式硬件设计，查找方法、计算平台与研究证据。
page_type: landing
status: draft
audience: 研究使用者、研究生、开发者与评审者
owner: 研究生维护，导师审阅研究主张
last_reviewed: 2026-12-01
reading_time: 2 minutes
primary_layer: L4
---

<!--
  Task entrypoints for phc2d readers.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# phc2d 文档

phc2d 研究能否从目标带隙出发，设计二维光子晶体的材料布局。正向 Global–Local 已完成阶段性研究，得到从晶胞预测能带的模型和冻结测试结果。[正向阶段结果](forward/results.md)

| 当前研究任务 | 从这里开始 |
|---|---|
| 正向代理改进 | [从全谱预测到带边选样](forward/planning/面向逆向设计的正向代理.md)比较指定带边损失、Global–Local 和 ConvNeXt 在主动学习中的命中与速度。[文献与引用](forward/planning/文献/README.md) |
| 数据生成与主动学习 | 决定下一个 MPB 标签花在哪个晶胞上，在独立候选池上比较主动与随机选样。先看[数据规划](data/planning/README.md#active-learning)，扩展数据域时再看[正方、六方与蜂窝结构](data/planning/README.md#lattice-scope)。 |
| 生成式硬件设计 | 从带对和频率生成晶胞，用整批输出检验条件控制。[逆向研究规划](inverse/planning/README.md)给出生成模型、已有晶胞优化及其物理判断标准。 |

跨机运行从[服务器选择与数据交接](指南/超算物理任务.md#server-routing)开始。查 FNO、ConvNeXt、主动学习、Attention、DDPM 或 DiT 时，从[方法知识库](方法/README.md#method-map)找到对应实现和实验；新论文的处理示例在[参考文献](参考/参考文献.md#paper-intake)。

<a id="推荐阅读顺序"></a>

- [**第一次预测能带**](开始/第一次正向预测.md) · 用合成数据训练小模型，读取测试晶胞的预测和目标频谱。
- [**用 MPB 回放已有候选**](指南/MPB回放已有候选.md) · 从候选 JSON、配套数据和 WSL 环境开始。
- [生成与排序候选](指南/逆向候选与回放.md) · 从 V2 目标频谱生成晶胞，再用冻结代理排序。
- [查看当前结论](结果/README.md) · 按领域读结果，按实验编号回查证据。
- [查参数与 API](参考/README.md) · 查 [`TargetSpec`](参考/TargetSpec.md)、[CLI 与配置](参考/CLI与配置.md)和[稳定 Python API](参考/API.md)。

<a id="_1"></a>
<a id="_2"></a>

## 按章节阅读 { #reading-chapters }

1. [开始使用](开始/README.md)从安装到首次预测，再介绍读懂项目所需的光子晶体基础。
2. [数据建设](data/README.md)说明晶胞怎样表征、能带标签怎样生成，以及如何核对数据划分和频率覆盖。
3. [正向预测](forward/README.md)从已知晶胞得到能带，或者在指定波矢处查询频率。
4. [逆向设计](inverse/README.md)从带隙目标出发，生成或优化晶胞，筛选候选并用 MPB 复算。
5. [物理验证](physics/README.md)解释 MPB 的带边复核和 Meep 的有限阵列计算。
6. [参考手册](参考/README.md)提供参数、CLI、数据格式、公式和源码入口。
7. [研究索引](结果/README.md)汇总各领域结论，并链接实验批次、总计划和历史记录。
8. [工程维护](engineering/README.md)介绍代码归属、兼容性检查和发布流程。

## 补充索引 { #_3 }

- [项目全景](概念/项目全景.md) · [概念](概念/README.md) · [方法](方法/README.md)
- [安装环境](开始/安装与环境.md) · [操作指南](指南/README.md) · [分级复现](指南/分级复现.md)
- [研究规划总览](planning/README.md) · [实验与证据库](results/README.md) · [历史档案](历史档案.md)
- [核心代码导航](参考/核心代码导航.md) · [文档与源码如何同步](collaboration.md#docs-source) · [项目地图](https://github.com/fangtoast/phc2d/blob/main/PROJECT_MAP.md)
