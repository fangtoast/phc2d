---
title: phc2d 文档
summary: 预测能带、生成晶胞、用 MPB 回放候选，或查找参数和研究证据。
page_type: landing
status: draft
audience: 研究使用者、研究生、开发者与评审者
owner: 研究生维护，导师审阅研究主张
last_reviewed: 2026-11-30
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

phc2d 用于预测二维光子晶体的能带、生成候选晶胞，以及用 MPB 复算能带和复核带隙。

<a id="推荐阅读顺序"></a>

- [**第一次预测能带**](开始/第一次正向预测.md) · 用合成数据训练小模型，读取测试晶胞的预测和目标频谱。
- [**用 MPB 回放已有候选**](指南/MPB回放已有候选.md) · 从候选 JSON、配套数据和 WSL 环境开始。
- [生成与排序候选](指南/逆向候选与回放.md) · 从 V2 目标频谱生成晶胞，再用冻结代理排序。
- [查看当前结论](结果/README.md) · 按领域读结果，按实验编号回查证据。
- [查看逆向设计的下一步](inverse/planning/README.md) · 查生成与形状优化各自的阶段和验收条件。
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
- [实验协议与决策](planning/README.md) · [实验与证据库](results/README.md) · [历史档案](历史档案.md)
- [核心代码导航](参考/核心代码导航.md) · [项目地图](https://github.com/fangtoast/phc2d/blob/main/PROJECT_MAP.md)
