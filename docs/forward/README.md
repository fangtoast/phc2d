---
title: 正向预测
summary: 从晶胞预测完整能带或查询给定波矢处的频率。
page_type: landing
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L2
---

<!--
  从晶胞预测完整能带或查询给定波矢处的频率。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 正向预测

正向预测从晶胞的材料分布得到能带。全谱代理一次输出给定波矢集合上的频率，连续查询代理还接收目标波矢并返回该点的频率。[第一次预测能带](../开始/第一次正向预测.md)展示怎样读取一次预测的形状与对应标签。

## 模型与操作

1. [正向与查询代理](methods/正向与查询代理.md)说明两种任务如何接收晶胞和波矢，以及输入、输出和误差指标各自的含义。
2. [训练与评估](../指南/训练与评估.md)说明如何固定数据划分和模型身份，用冻结权重评估，并核对指标与预测数组。

## 结果与进展

1. [当前结论](results.md)按比较范围查看已有模型结果。比较误差前，先对齐数据域、划分、波矢与能带范围。
2. [研究规划](planning/README.md)记录下一步要验证的模型和数据条件。

实现入口见[正向训练与评估](../../src/phc2d/forward/__init__.py)、[模型目录](../../src/phc2d/models/__init__.py)和[连续查询](../../src/phc2d/query/__init__.py)。
