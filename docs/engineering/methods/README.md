---
title: 架构与兼容
summary: 按改动类型定位源码、既有调用方和验证方法。
page_type: reference
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L4
---

<!--
  按改动类型定位源码、既有调用方和验证方法。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 架构与兼容

修改一个入口前，先查它对使用者承诺的行为。同一个模块可能同时被 Python 导入、命令行和历史作业调用。

| 需要核对什么 | 来源 |
|---|---|
| 源码归属和依赖方向 | [系统架构](../../参考/系统架构.md) · [核心代码导航](../../参考/核心代码导航.md) |
| 稳定接口、旧模块和已退役的路径 | [公共 API 与兼容性](../../参考/公共API与兼容性.md) |
| CLI 参数和配置 | [CLI 与配置](../../参考/CLI与配置.md) |
| 变更后的测试与文档构建 | [维护与发布](../../指南/维护与发布.md) |
