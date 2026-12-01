---
title: 工程维护
summary: 查找仓库架构、当前迁移范围、文档构建和公共接口。
page_type: landing
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-01
reading_time: 2 minutes
primary_layer: L4
---

<!--
  查找仓库架构、当前迁移范围、文档构建和公共接口。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 工程维护

工程维护从待修改的模块、公共接口或待发布产物出发，核对代码归属、兼容约定与交付检查。修改前先确定哪些调用方和文档会受影响。

## 架构与发布

1. [架构与兼容](methods/README.md)说明如何查模块所有者、兼容入口和调用方向。
2. [维护与发布](../指南/维护与发布.md)给出从本地检查到文档预览及版本发布的步骤。[工程约定](../conventions.md)说明文件归属和日常维护规则。
3. [文档与源码如何同步](../collaboration.md#docs-source)用主动选样举例说明，改选样规则、换实验参数、得到新物理结果时分别要维护什么。
4. [服务器选择与交接](../指南/超算物理任务.md#server-routing)说明怎样在 N40、N56 上训练或采样，怎样把数据和候选交给 M9，并把求解结果交回对应实验。

## 工程进展

从[核验结果](results.md)查已测过的兼容范围，再从[工程规划](planning/README.md)查下一阶段及其验收条件。

实现入口见[命令入口](../../src/phc2d/cli/__init__.py)、[报告与审计](../../src/phc2d/reporting/__init__.py)和[运行产物](../../src/phc2d/artifacts/__init__.py)。
