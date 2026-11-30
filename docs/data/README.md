---
title: 数据建设
summary: 查阅晶胞数据的生成、频率覆盖、划分与验证。
page_type: landing
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L2
---

<!--
  查阅晶胞数据的生成、频率覆盖、划分与验证。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 数据建设

数据工作交付晶胞、能带和可复用的训练与评估划分。选数据先看[数据目录](../../data/README.md)；核查某个频率能否用于逆向设计，应查看该带对的覆盖记录。

| 要做什么 | 入口 |
|---|---|
| 理解晶胞的两种表示和计算流程 | [全胞双路线](methods/全胞双路线.md) · [数据生成指南](../指南/数据生成.md) |
| 了解下一阶段与数据可用范围 | [数据总体计划](planning/README.md) · [数据结论](results.md) |
| 查找实现 | [数据读取和表示](../../src/phc2d/data/__init__.py) · [结构生成器](../../src/phc2d/generators/__init__.py) · [求解器接口](../../src/phc2d/solvers/__init__.py) |
