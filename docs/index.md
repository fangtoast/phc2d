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

## 正向预测与逆向设计

已知晶胞时可查[正向预测](forward/README.md)的频谱和波矢查询方法。给定目标频率或已有初始晶胞时，从[逆向设计](inverse/README.md)进入生成与形状优化两条路线。

## 数据从哪里来，设计怎样检验

[数据建设](data/README.md)汇总晶胞生成、数据表征与选样。[物理验证](physics/README.md)汇总 MPB 带边复核与 Meep 有限阵列计算。

## 去哪里继续阅读

- [项目全景](概念/项目全景.md) · [概念](概念/README.md) · [方法](方法/README.md)
- [安装环境](开始/安装与环境.md) · [操作指南](指南/README.md) · [分级复现](指南/分级复现.md)
- [实验协议与决策](planning/README.md) · [实验与证据库](results/README.md) · [历史档案](历史档案.md)
- [工程维护](engineering/README.md) · [核心代码导航](参考/核心代码导航.md) · [项目地图](https://github.com/fangtoast/phc2d/blob/main/PROJECT_MAP.md)
