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

数据建设把晶胞几何、材料和求解配置转换为可追溯的能带标签与训练、验证、测试划分。使用已有数据前，先到[数据目录](../../data/README.md)核对版本、来源和划分。

## 数据与表征

1. [数据与表征](../概念/数据与表征.md)把几何参数、栅格、波矢和频率标签对应起来，帮助读者选择输入格式。
2. [全胞双路线](methods/全胞双路线.md)说明两类结构怎样生成，以及怎样用 MPB 得到对应频谱。

## 生成与验收

1. 按[数据生成](../指南/数据生成.md)选生成方式，核对结构、标签、划分与来源字段。
2. 从[当前结论](results.md)查已有数据的验收范围和带对覆盖。某个带对的样本量与该带对内可用的频率范围需分别核对。
3. [研究规划](planning/README.md)记录接下来要补齐的数据与验收条件。确认输入合同后，可继续[正向预测](../forward/README.md)训练模型。

实现入口见[数据读取和表示](../../src/phc2d/data/__init__.py)、[结构生成器](../../src/phc2d/generators/__init__.py)和[求解器接口](../../src/phc2d/solvers/__init__.py)。
