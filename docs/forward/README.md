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

给定晶胞的材料分布，正向代理预测能带；连续查询代理还接收一个波矢，返回该点的频率。第一次运行可跟随[单晶胞预测示例](../开始/第一次正向预测.md)。

| 要做什么 | 入口 |
|---|---|
| 了解输入、输出和模型 | [正向与查询代理](methods/正向与查询代理.md) |
| 查看阶段和已有比较 | [正向总计划](planning/README.md) · [正向结论](results.md) |
| 查找实现 | [训练与评估](../../src/phc2d/forward/__init__.py) · [模型目录](../../src/phc2d/models/__init__.py) · [连续查询](../../src/phc2d/query/__init__.py) |
