---
title: 工程维护
summary: 查找仓库架构、当前迁移范围、文档构建和公共接口。
page_type: landing
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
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

维护工作围绕公共接口、可复现的运行产物与文档站展开。

| 要做什么 | 入口 |
|---|---|
| 找模块所有者、判断改动会影响谁 | [架构与兼容](methods/README.md) |
| 查阶段、已核验边界与待审事项 | [工程总体计划](planning/README.md) · [工程核验结果](results.md) |
| 构建项目或发布文档 | [维护与发布](../指南/维护与发布.md) · [工程约定](../conventions.md) |
| 查找实现 | [命令入口](../../src/phc2d/cli/__init__.py) · [报告与审计](../../src/phc2d/reporting/__init__.py) · [运行产物](../../src/phc2d/artifacts/__init__.py) |
