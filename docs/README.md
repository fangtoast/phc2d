---
title: 文档目录
summary: 从仓库阅读项目愿景、教程、方法、实验与维护说明。
page_type: landing
status: draft
audience: 科研接手者、研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 3 minutes
primary_layer: L4
---

<!--
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 文档目录

从[项目全景](概念/项目全景.md)开始，看看怎样把希望得到的光学性质变成可以检验的晶胞设计。若在浏览器阅读，[首页](index.md)可以直接调整工作频率，比较两个晶胞的带隙。仓库里可以打开[同一案例的静态图和计算过程](planning/生成式逆向/按目标频率设计光子晶体.md)。

## 动手完成一个设计判断

先在 [MPB 里改变圆柱半径](开始/用MPB计算第一张能带图.md)，再[从数组验算目标频率](开始/从能带判断设计是否合格.md)。前者需要求解环境，后者用四行已有结果，安装基础包即可复算。接着训练正向代理、比较逆向候选、复核已有清单，最后判断复现到了哪一步。

## 按章节阅读

| 研究问题 | 从哪里开始 | 怎样实践或查证 |
|---|---|---|
| 我接手的材料能做什么？ | [项目入门](开始/README.md) | [第一次正向预测](开始/第一次正向预测.md) |
| 从目标怎样反求形状？ | [逆向设计](inverse/README.md) | [生成与排序 V2 候选](指南/逆向候选与回放.md) |
| 如何快速比较很多结构？ | [正向预测](forward/README.md) | [训练与冻结评估](指南/训练与评估.md) |
| 缺哪些样本，下次算什么？ | [数据建设](data/README.md) | [主动选样](data/methods/主动学习.md) |
| 如何确认结构满足要求？ | [物理与器件](physics/README.md) | [用 MPB 回放已有候选](指南/MPB回放已有候选.md) |
| 已有哪些可靠结论？ | [当前结果](结果/README.md) | [实验与证据库](results/README.md) |
| 怎样核对单位、维度、接口？ | [参考手册](参考/README.md) | [公式与指标](参考/公式与指标/README.md) |
| 改动会影响哪些模块？ | [工程维护](engineering/README.md) | [从源码到回归测试](engineering/methods/README.md) |

## 按用途查阅

需要背景时，查[概念](概念/README.md)与[方法](方法/README.md)。需要运行时，查[操作指南](指南/README.md)与[分级复现](指南/分级复现.md)。服务器分工和数据交接见[超算物理任务](指南/超算物理任务.md)。

项目主线和待决事项由[项目地图](../PROJECT_MAP.md)维护。研究索引集中收录[各领域规划](planning/README.md)、[专题报告](reports/README.md)、[专题文献](forward/planning/文献/README.md)和[历史档案](历史档案.md)。实验条件以对应协议和原始求解记录为准。

维护时先读[文档与源码如何同步](collaboration.md#docs-source)、[工程约定](conventions.md)和[构建与发布](指南/维护与发布.md)。网站导航和仓库路径分开维护，移动页面前先检查旧地址和锚点。
