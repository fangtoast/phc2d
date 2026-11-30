---
title: 工程核验结果
summary: 查阅当前源码职责、兼容入口与权重复核范围。
page_type: landing
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L4
---

<!--
  查阅当前源码职责、兼容入口与权重复核范围。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 工程核验结果

1. 在 `ba63fd9a`，CLI 的绘图和数据子命令按调用加载科学依赖；公共入口及其依赖方向已有[接口合约测试](../../tests/test_public_api_contracts.py)和[源码归属测试](../../tests/test_source_ownership.py)。
2. EXP-FWD-007 的三个历史权重已有固定输入的 CPU 输出核对记录；EXP-FWD-026 的 K5-Graded seed 0 仍缺指定 SHA 的权重。[迁移与验收记录](../planning/项目代码结构重构/架构调整与迁移计划.md)

[工程总体计划](planning/README.md) · [公共接口](../参考/公共API与兼容性.md)
